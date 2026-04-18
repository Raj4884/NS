from mongoengine import Document, StringField, FloatField, DateTimeField, ReferenceField, IntField, ListField, EmbeddedDocument, EmbeddedDocumentField
from datetime import datetime

class LawImpact(EmbeddedDocument):
    law_id = StringField() # Link back to the full Law document
    precedent_title = StringField()
    precedent_citation = StringField()
    source = StringField()
    relevance_score = FloatField()
    impact_level = StringField(choices=['High', 'Medium', 'Low'])
    url = StringField()
    impact_explanation = StringField()
    section_matches = ListField(StringField())
    raw_score = FloatField()

class Case(Document):
    meta = {
        'collection': 'cases',
        'strict': False, # 🔥 THIS IS THE MAGIC KEY: Stop crashing on extra/missing fields
        'indexes': [
            'case_type',
            'case_number',
            '-created_at',
            'predicted_priority',
            'status'
        ]
    }
    
    case_number = StringField(required=True)
    case_type = StringField(required=True)
    title = StringField(required=True)
    description = StringField()
    filing_date = DateTimeField(required=True)
    status = StringField(default='Pending')
    stage = StringField(default='Trial')
    social_sensitivity = IntField(default=5)
    
    court_type = StringField(default='District Court')
    court_name = StringField()
    high_court_name = StringField()
    
    urgency = StringField(default='Medium')
    number_of_evidence = IntField(default=0)
    hearing_count = IntField(default=0) # New Field
    
    priority_score = FloatField(default=50.0)
    predicted_priority = StringField(default='Medium')
    priority_reasoning = StringField() 
    rationale = StringField() 
    
    created_at = DateTimeField(default=datetime.utcnow)
    updated_at = DateTimeField(default=datetime.utcnow)
    
    impact_reports = ListField(EmbeddedDocumentField(LawImpact))
    
    lawyer = ReferenceField('User')
    citizen = ReferenceField('User')

    def _generate_dynamic_rationale(self):
        """Generates a professional, case-specific rationale."""
        days = (datetime.utcnow() - self.filing_date).days
        evidence = self.number_of_evidence
        hearings = getattr(self, 'hearing_count', 0)
        
        base = f"After {days} days of pendency and {hearings} hearings, this {self.case_type} matter "
        
        if self.predicted_priority == 'High':
            base += f"has been flagged as a critical priority. With {evidence} recorded pieces of evidence, "
            base += "immediate judicial intervention is recommended to prevent further delays in justice delivery."
        elif self.urgency == 'High':
            base += f"requires expedited processing due to its urgent nature. The current evidence lifecycle "
            base += f"({evidence} documents) is complete and ready for final determination."
        else:
            base += f"is progressing through the standard trial phase. Analysis indicates a stable trajectory "
            base += f"with {evidence} evidence items currently under review."
            
        return base

    def to_dict(self):
        # 🛡️ BULLETPROOF SERIALIZATION
        try:
            pending_days = (datetime.utcnow() - self.filing_date).days if hasattr(self, 'filing_date') and self.filing_date else 0
            
            d = {
                'id': str(self.id),
                'case_number': getattr(self, 'case_number', 'N/A'),
                'case_type': getattr(self, 'case_type', 'N/A'),
                'title': getattr(self, 'title', 'Untitled Matter'),
                'description': getattr(self, 'description', ''),
                'filing_date': self.filing_date.isoformat() if hasattr(self, 'filing_date') and self.filing_date else None,
                'registration_date': self.filing_date.isoformat() if hasattr(self, 'filing_date') and self.filing_date else None,
                'status': getattr(self, 'status', 'Pending'),
                'court_type': getattr(self, 'court_type', 'District Court'),
                'court_name': getattr(self, 'court_name', 'General Jurisdiction'),
                'priority_score': getattr(self, 'priority_score', 50.0),
                'predicted_priority': getattr(self, 'predicted_priority', 'Medium'),
                'priority_reasoning': getattr(self, 'priority_reasoning') or self._generate_dynamic_rationale(),
                'rationale': getattr(self, 'rationale') or self._generate_dynamic_rationale(),
                'number_of_evidence': getattr(self, 'number_of_evidence', 0),
                'hearing_count': getattr(self, 'hearing_count', 0),
                'pending_days': pending_days,
                'stage': getattr(self, 'stage', 'Trial'),
                'impact_reports': [
                    {
                        'law_id': r.law_id,
                        'precedent_title': r.precedent_title,
                        'impact_explanation': r.impact_explanation,
                        'impact_level': r.impact_level
                    } for r in (self.impact_reports or [])
                ]
            }
            return d
        except Exception as e:
            # Fallback for completely corrupt records
            return {'id': str(self.id), 'title': 'Error Processing Record', 'error': str(e)}
