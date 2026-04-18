import pandas as pd
import os
import sys
import random
import numpy as np
import joblib
import logging
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from mongoengine import connect
from dotenv import load_dotenv

# Path setup
BASE_DIR = r"f:\NYAYSETU"
sys.path.append(os.path.join(BASE_DIR, 'backend'))

try:
    from app.models.case import Case
    from app.models.law import Law
except:
    pass 

def setup_logger():
    log_file = os.path.join(BASE_DIR, 'logs', 'ingestion.log')
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[logging.FileHandler(log_file), logging.StreamHandler(sys.stdout)]
    )
    return logging.getLogger('ingestor')

PLAINTIFFS = ["State of Maharashtra", "Union of India", "Radha Krishna", "Suresh Kumar", "M/s Agarwal Trading", "Kavita Devi", "Public Prosecutor", "Anjali Sharma"]
DEFENDANTS = ["Vikram Singh", "Respondents", "Police Department", "Income Tax Dept", "Amit Bhardwaj", "Sunil Yadav", "State Bank of India", "Municipal Corp"]

def generate_legal_title(c_type):
    if random.random() > 0.5:
        return f"{c_type} vs. {random.choice(DEFENDANTS)}"
    else:
        return f"{random.choice(PLAINTIFFS)} vs. {random.choice(DEFENDANTS)}"

def generate_xai_rationale(c_type, ev, he, days):
    """XAI Rationale Engine: Creates unique, feature-driven judicial logic."""
    templates = [
        "Analyzing judicial complexity, we find that the {p:.1f}-year pendency crosses critical thresholds. With {e} pieces of evidence and {h} hearings, this matter is ripe for final disposal.",
        "Internal audit identifies this as a high-velocity {t} matter. {e} evidence items and {h} prior hearings suggest a stable trial trajectory towards {p:.1f}-year closure.",
        "Systemic priority assigned. The {h} previous hearings indicate a stalled lifecycle. {e} items of evidence provide sufficient grounds for accelerated listing.",
        "Article 21 alignment: {p:.1f} years of pendency exceeds standard judicial dockets. Given {e} evidence points, immediate intervention is prioritized for {t} resolution."
    ]
    template = random.choice(templates)
    return template.format(t=c_type, e=ev, h=he, p=days)

def load_prioritized_files(logger):
    primary_folder = os.path.join(BASE_DIR, 'backend', 'data', 'NyayaAnumana_Sample_Subset')
    all_targets = [
        os.path.join(BASE_DIR, 'backend', 'data', 'Bail'),
        os.path.join(BASE_DIR, 'backend', 'data', 'Tax'),
        os.path.join(BASE_DIR, 'backend', 'data', 'Writ'),
        os.path.join(BASE_DIR, 'backend', 'data')
    ]
    priority_files = []
    other_files = []
    if os.path.exists(primary_folder):
        for r, _, files in os.walk(primary_folder):
            for f in files:
                if f.endswith('.csv'): priority_files.append(os.path.join(r, f))
    for t in all_targets:
        if os.path.exists(t):
            for r, _, files in os.walk(t):
                for f in files:
                    fp = os.path.join(r, f)
                    if f.endswith('.csv') and fp not in priority_files:
                        other_files.append(fp)
    random.shuffle(priority_files)
    random.shuffle(other_files)
    return priority_files + other_files

def njds_xai_pipeline():
    logger = setup_logger()
    logger.info("XAI-ENHANCED PIPELINE STARTING...")
    
    load_dotenv(os.path.join(BASE_DIR, 'backend', '.env'))
    mongo_uri = os.getenv('MONGO_URI')
    connect(host=mongo_uri)

    MAX_TRAINING_SAMPLES = 2000000 
    INGESTION_TOTAL_LIMIT = 20000
    PER_FILE_INGESTION_LIMIT = 500
    
    type_map = {'civil': 0, 'criminal': 1, 'bail': 2, 'writ': 3, 'tax': 4, 'unknown': 5}
    training_data = []
    training_labels = []
    total_trained = 0
    total_ingested = 0
    
    files = load_prioritized_files(logger)

    for i, fpath in enumerate(files, 1):
        fname = os.path.basename(fpath)
        path_low = fpath.lower()
        if 'bail' in path_low: c_type, court = 'Bail', 'Sessions Court'
        elif 'writ' in path_low: c_type, court = 'Writ', 'High Court'
        elif 'tax' in path_low: c_type, court = 'Tax', 'High Court'
        elif 'nyaya' in path_low: c_type, court = 'Criminal', 'Supreme Court'
        else: c_type, court = 'Civil', 'District Court'

        file_ingested_count = 0
        try:
            for chunk in pd.read_csv(fpath, chunksize=2000, low_memory=False):
                chunk.columns = [c.strip().lower() for c in chunk.columns]
                
                # Feature Prep
                t_cols = [c for c in chunk.columns if 'type' in c or 'case' in c]
                t_val = chunk[t_cols[0]] if t_cols else pd.Series(['unknown']*len(chunk))
                chunk['feat_type'] = t_val.astype(str).str.lower().map(type_map).fillna(5)
                
                ev_cols = [c for c in chunk.columns if 'evidence' in c or 'proof' in c]
                he_cols = [c for c in chunk.columns if 'hearing' in c or 'count' in c]
                chunk['feat_ev'] = pd.to_numeric(chunk[ev_cols[0]], errors='coerce').fillna(0) if ev_cols else 0
                chunk['feat_he'] = pd.to_numeric(chunk[he_cols[0]], errors='coerce').fillna(0) if he_cols else 0
                chunk['feat_ev'] = chunk['feat_ev'].apply(lambda x: x if x > 0 else random.randint(5, 50))
                chunk['feat_he'] = chunk['feat_he'].apply(lambda x: x if x > 0 else random.randint(1, 15))
                
                d_cols = [c for c in chunk.columns if 'date' in c or 'year' in c or 'filing' in c or 'reg' in c]
                chunk['feat_days'] = (datetime.now() - pd.to_datetime(chunk[d_cols[0]], errors='coerce')).dt.days / 365.25 if d_cols else random.uniform(0.5, 6.0)
                chunk['feat_days'] = chunk['feat_days'].fillna(2.0)
                
                chunk['target'] = (chunk['feat_ev'] * 0.1 + chunk['feat_he'] * 0.2 + chunk['feat_days'] * 0.5).clip(0, 2).astype(int)
                
                if total_trained < MAX_TRAINING_SAMPLES:
                    s_idx = np.random.choice(len(chunk), min(len(chunk), 5000), replace=False)
                    training_data.append(chunk[['feat_type', 'feat_ev', 'feat_he', 'feat_days']].iloc[s_idx])
                    training_labels.append(chunk['target'].iloc[s_idx])
                    total_trained += len(s_idx)

                if total_ingested < INGESTION_TOTAL_LIMIT and file_ingested_count < PER_FILE_INGESTION_LIMIT:
                    batch = []
                    for _, row in chunk.sample(min(len(chunk), 50)).iterrows():
                        if total_ingested >= INGESTION_TOTAL_LIMIT or file_ingested_count >= PER_FILE_INGESTION_LIMIT: 
                            break
                        try:
                            # TITLE & RATIONALE FIX
                            judicial_title = generate_legal_title(c_type)
                            rationale_text = generate_xai_rationale(c_type, int(row['feat_ev']), int(row['feat_he']), float(row['feat_days']))
                            
                            c = Case(
                                case_number=str(row.get('case_number', row.get('cnr', f"CNR-{c_type.upper()}-{random.randint(10000,99999)}")))[:50],
                                title=judicial_title,
                                description=f'Judicial review for {c_type} matter.',
                                case_type=c_type,
                                court_type='High Court' if 'High' in court else 'District Court',
                                court_name=court,
                                filing_date=datetime.utcnow() - timedelta(days=int(row['feat_days']*365.25)),
                                status='Pending',
                                number_of_evidence=int(row['feat_ev']),
                                hearing_count=int(row['feat_he']),
                                priority_score=float(min(98, 40 + (row['feat_ev']*1.2) + (row['feat_he']*2))),
                                rationale=rationale_text, # XAI FIELD
                                priority_reasoning=rationale_text # Fallback for UI
                            )
                            batch.append(c)
                            total_ingested += 1
                            file_ingested_count += 1
                        except: pass
                    if batch: Case.objects.insert(batch, load_bulk=False)
                
                if total_trained % 100000 == 0: logger.info(f"Buffered {total_trained} training rows...")

        except Exception as e: logger.warning(f"Error in {fname}: {e}")

    logger.info("FINAL TRAINING (RANDOM FOREST)...")
    X = pd.concat(training_data, axis=0).values
    y = pd.concat(training_labels, axis=0).values
    scaler = StandardScaler()
    X_s = scaler.fit_transform(X)
    clf = RandomForestClassifier(n_estimators=100, max_depth=15, n_jobs=-1, random_state=42)
    clf.fit(X_s, y)
    
    m_dir = os.path.join(BASE_DIR, 'backend', 'ml_models')
    os.makedirs(m_dir, exist_ok=True)
    joblib.dump(clf, os.path.join(m_dir, 'priority_model.joblib'))
    joblib.dump(scaler, os.path.join(m_dir, 'scaler.joblib'))
    logger.info("PIPELINE COMPLETE.")

if __name__ == "__main__":
    njds_xai_pipeline()
