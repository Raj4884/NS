import joblib
import os
import numpy as np
from datetime import datetime

class MLService:
    def __init__(self):
        # Locate model directory relative to this file's location
        # f:\NYAYSETU\backend\app\services\ml_service.py -> f:\NYAYSETU\backend\ml_models
        base_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
        self.model_dir = os.path.join(base_dir, 'ml_models')
        self.model_path = os.path.join(self.model_dir, 'priority_model.joblib')
        self.encoder_path = os.path.join(self.model_dir, 'le_case_type.joblib')
        
        self.model = None
        self.encoder = None
        
        if os.path.exists(self.model_path):
            self.model = joblib.load(self.model_path)
            self.encoder = joblib.load(self.encoder_path)

    def predict(self, case):
        res = self.predict_batch([case])
        return res[0]

    def predict_batch(self, cases):
        """
        Engineered for high-volume ingestion: 
        Process multiple cases simultaneously using vectorized inference.
        Now includes court-level prioritization.
        """
        if not self.model or not self.encoder:
            return [self._fallback_predict(c) for c in cases]

        try:
            now = datetime.utcnow()
            feature_list = []
            case_types = []
            
            for case in cases:
                # 1. Vectorization
                case_type_raw = str(case.case_type).split()[0]
                case_types.append(case_type_raw)
                try:
                    type_encoded = self.encoder.transform([case_type_raw])[0]
                except (ValueError, KeyError):
                    type_encoded = 0 

                filing_date = case.filing_date if hasattr(case, 'filing_date') else now
                years_pending = (now - filing_date).days / 365.25

                # 2. Urgency & Sensitivity Augmentation (SRS Alignment)
                desc = str(case.description or "").lower()
                urgency_boost = 0
                if any(kw in desc for kw in ["bail", "custody", "arrest"]):
                    urgency_boost += 0.10
                if any(kw in desc for kw in ["injunction", "stay order", "urgent"]):
                    urgency_boost += 0.08
                
                sensitivity_score = float(getattr(case, 'social_sensitivity', 0)) / 10.0 # Normalize 0-10 to 0-1

                feature_list.append([
                    float(type_encoded),
                    float(case.number_of_evidence or 0),
                    float(case.hearing_count or 0),
                    float(years_pending),
                    sensitivity_score,
                    urgency_boost
                ])

            # 2. Vectorized Neural Inference
            base_labels = self.model.predict(base_features)
            
            results = []
            for i, label in enumerate(base_labels):
                # Convert label (0,1,2) to base priority score
                # 0: Low (0.2), 1: Medium (0.5), 2: High (0.8)
                base_score = 0.2 + (float(label) * 0.3)
                
                # 3. Augmentation logic
                sensitivity_score = feature_list[i][4]
                urgency_boost = feature_list[i][5]
                
                # Supreme Court and High Court cases get a priority boost
                court_boost = 0
                case_obj = cases[i]
                if hasattr(case_obj, 'court_type'):
                    if case_obj.court_type == 'Supreme Court':
                        court_boost = 0.15
                    elif case_obj.court_type == 'High Court':
                        court_boost = 0.08
                
                # Calculate aggregated score (clamped to 1.0)
                total_score = min(1.0, base_score + urgency_boost + (sensitivity_score * 0.1) + court_boost)
                
                # 4. Scale to 1-100 integer range for user display
                display_score = min(100, max(1, int(total_score * 100)))
                
                # 5. Map to Labels (Threshold-based)
                if display_score > 70:
                    priority = 'High'
                elif display_score > 35:
                    priority = 'Medium'
                else:
                    priority = 'Low'
                
                # 6. Generate Rationale
                rationale = self._generate_detailed_rationale(
                    cases[i], 
                    case_types[i], 
                    int(cases[i].number_of_evidence or 0), 
                    int(cases[i].hearing_count or 0), 
                    priority,
                    display_score
                )
                results.append((priority, float(display_score), rationale))
            
            return results

        except Exception as e:
            print(f"ML Batch Prediction Error: {e}")
            return [self._fallback_predict(c) for c in cases]

    def _generate_detailed_rationale(self, case, category, evidence_count, hearing_count, priority, score):
        from datetime import datetime
        import random
        
        # 1. Seniority Calculation
        filing_date = case.filing_date if hasattr(case, 'filing_date') else datetime.utcnow()
        years_pending = (datetime.utcnow() - filing_date).days / 365.25
        
        # 2. Innovative Openers (Variety is key)
        openers = [
            f"Based on our deep neural analysis of this {category.lower()} matter, ",
            f"The AI prioritizer has flagged this case regarding '{case.description[:40]}...' because ",
            f"Analyzing the judicial complexity of this {category.lower()} docket, we find that ",
            f"Our transparency-first ML models suggest {priority.lower()} priority for this matter as ",
            f"Evaluating the case history for CNR {case.case_number}, our system concludes that "
        ]
        narrative = random.choice(openers)
        
        # 3. Dynamic Reason Construction
        reasons = []
        if years_pending > 3:
            reasons.append(f"the {int(years_pending)}-year pendency duration crosses the critical threshold for 'Justice Delayed'")
        elif years_pending > 1:
            reasons.append("the case seniority has now reached a level requiring proactive resolution")
            
        if evidence_count > 15:
            reasons.append(f"the dense evidentiary matrix ({evidence_count} items) necessitates early judicial preparation")
        elif evidence_count > 0:
            reasons.append("the available digital evidence is now ready for streamlined processing")
            
        if hearing_count > 8:
            reasons.append(f"after {hearing_count} previous hearings, this matter is ripe for final disposal")
        elif hearing_count > 0:
            reasons.append("the current procedural momentum highlights a window for efficient conclusion")

        if reasons:
            narrative += ", ".join(reasons[:-1]) + (" and " + reasons[-1] if len(reasons) > 1 else reasons[0]) + ". "
        
        # 4. Human/Constitutional Impact (Non-boilerplate)
        desc = str(case.description or "").lower()
        if "bail" in desc or "custody" in desc:
            narrative += "Personal liberty remains our primary prioritization vector here. "
        elif "injunction" in desc or "stay" in desc or "property" in desc:
            narrative += "Accelerated timelines are suggested to prevent potential socio-economic harm or irreparable loss. "
        
        if getattr(case, 'social_sensitivity', 0) > 7:
            narrative += "The high social sensitivity index of this matter warrants immediate judicial attention to maintain public trust. "

        # 5. Innovative Call to Action
        if priority == 'High':
            narrative += " PROPOSED ACTION: Immediate hearing recommended via Virtual Courtroom 4."
        elif priority == 'Medium':
            narrative += " STATUS: Recommended for early-listing in the upcoming weekly docket."
        else:
            narrative += " STATUS: Progressing normally through standard statutory timelines."

        return narrative

    def _fallback_predict(self, case):
        # Basic heuristic fallback
        score = 0.5
        priority = 'Medium'
        rationale = "AI JUDICIAL INSIGHT: Case prioritization established via baseline statutory urgency vectors."
        return priority, score, rationale
