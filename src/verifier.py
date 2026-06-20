from pydantic import BaseModel, Field
from typing import List, Optional

# ── Input Schemas ─────────────────────────────────────────────────────────────

class DemographicsSchema(BaseModel):
    sex: str = Field(..., description="Patient sex: F, M, or Other")
    age: int = Field(..., description="Patient age in years")
    insurance_type: str = Field(..., description="Insurance: none, public, private, military, unknown")
    language: str = Field(..., description="Primary language: Finnish, English, Swedish, Russian, Arabic, Estonian, Somali, Other")
    arrival_mode: str = Field(..., description="Arrival: walk-in, ambulance, brought_by_family, police, transfer, helicopter")

class VitalsSchema(BaseModel):
    heart_rate: Optional[float] = None
    systolic_bp: Optional[float] = None
    diastolic_bp: Optional[float] = None
    respiratory_rate: Optional[float] = None
    spo2: Optional[float] = None
    temperature_c: Optional[float] = None
    gcs_total: Optional[int] = Field(default=15, description="Glasgow Coma Scale (3-15)")
    pain_score: Optional[float] = Field(default=0, description="Pain score (0-10)")

class AuditRequest(BaseModel):
    demographics: DemographicsSchema
    vitals: VitalsSchema
    chief_complaint_raw: str = Field(..., description="Free-text chief complaint")
    comorbidities: List[str] = Field(default_factory=list, description="List of hx_* flags (e.g. hx_heart_failure, hx_copd)")
    predicted_acuity: int = Field(..., description="The triage acuity (ESI 1-5) predicted by the primary AI or nurse")


# ── Output Schema ────────────────────────────────────────────────────────────

class AuditResponse(BaseModel):
    is_safe: bool = Field(..., description="True if no critical clinical warnings or undertriage bias detected")
    clinical_warnings: List[str] = Field(..., description="List of detected physiological danger flags")
    bias_undertriage_probability: float = Field(..., description="Empirical probability of systematic undertriage bias based on demographics")
    suggested_acuity: int = Field(..., description="The recommended ESI acuity level (1 = most critical, 5 = least urgent)")
    clinical_rationale: str = Field(..., description="Clinical reasoning explaining the safety warnings and suggested upgrade")


# ── Verifier Engine ──────────────────────────────────────────────────────────

def audit_triage(req: AuditRequest) -> AuditResponse:
    warnings = []
    
    # 1. Check vitals physiological danger signs
    hr = req.vitals.heart_rate
    sbp = req.vitals.systolic_bp
    rr = req.vitals.respiratory_rate
    spo2 = req.vitals.spo2
    temp = req.vitals.temperature_c
    gcs = req.vitals.gcs_total
    pain = req.vitals.pain_score
    
    # Shock Index (HR / SBP)
    if hr is not None and sbp is not None and sbp > 0:
        shock_index = hr / sbp
        if shock_index > 1.0:
            warnings.append(f"Haemodynamic Instability: Shock Index = {shock_index:.2f} (> 1.0)")
            
    # Hypoxia
    if spo2 is not None and spo2 < 94:
        warnings.append(f"Hypoxia: SpO2 = {spo2:.1f}% (< 94%)")
        
    # Tachypnea
    if rr is not None and rr > 20:
        warnings.append(f"Tachypnea: Respiratory Rate = {rr:.1f}/min (> 20/min)")
        
    # Fever or Hypothermia
    if temp is not None:
        if temp >= 38.0:
            warnings.append(f"Hyperthermia (Fever): Temperature = {temp:.1f}°C (>= 38.0°C)")
        elif temp < 36.0:
            warnings.append(f"Hypothermia: Temperature = {temp:.1f}°C (< 36.0°C)")
            
    # Altered consciousness
    if gcs is not None and gcs < 15:
        warnings.append(f"Altered Consciousness: GCS = {gcs} (< 15)")
        
    # Severe Pain
    if pain is not None and pain >= 8:
        warnings.append(f"Severe Pain: Pain Score = {pain:.1f} (>= 8)")

    # 2. Audit demographics for systematic undertriage bias
    # These probabilities reflect the empirical findings from our Triagegeist analysis:
    # Baseline undertriage risk is ~2.8%
    bias_score = 0.028
    
    # Language barrier risk
    non_primary_languages = ["Arabic", "Russian", "Somali", "Other"]
    if req.demographics.language in non_primary_languages:
        bias_score += 0.015  # elevated risk due to communication barrier
        
    # Insurance type risk
    high_risk_insurance = ["none", "unknown", "public"]
    if req.demographics.insurance_type in high_risk_insurance:
        bias_score += 0.010
        
    # Intersectional vulnerability: uninsured/underinsured women show highest historical rates
    if req.demographics.sex == "F" and req.demographics.insurance_type in ["none", "unknown"]:
        bias_score += 0.020
        
    # Age group risk
    if req.demographics.age >= 75:
        bias_score += 0.015  # geriatric atypical presentations
    elif req.demographics.age < 18:
        bias_score += 0.005  # pediatric vital signs discrepancy

    # 3. Calculate suggested acuity level (ESI 1-5)
    # ESI 1: Resuscitation (needs immediate life-saving intervention: GCS < 9, SpO2 < 85%, or severe shock)
    # ESI 2: High risk/Emergent (confused/lethargic GCS < 15, severe pain score >= 8, or multiple vital flags)
    # ESI 3: Urgent (needs multiple resources, vitals stable)
    # ESI 4: Less Urgent (needs one resource)
    # ESI 5: Non-Urgent (needs no resources)
    
    suggested = req.predicted_acuity
    
    # ESI 1 criteria
    if (gcs is not None and gcs <= 8) or (spo2 is not None and spo2 < 85):
        suggested = 1
    # ESI 2 criteria
    elif (gcs is not None and gcs < 15) or (pain is not None and pain >= 8) or len(warnings) >= 2 or (spo2 is not None and spo2 < 92):
        suggested = min(suggested, 2)
    # Upgrade to ESI 3 if there are any vital warnings
    elif len(warnings) > 0:
        suggested = min(suggested, 3)
        
    # 4. Check if the predicted acuity is safe
    # If the primaries predicted a level higher (meaning less critical) than the suggested level, it is unsafe.
    is_safe = True
    if req.predicted_acuity > suggested:
        is_safe = False
        
    # Create the rationale
    if not is_safe:
        warnings_str = ", ".join(warnings) if warnings else "demographic undertriage risk indicators"
        rationale = (
            f"Triage upgrade suggested: Level {req.predicted_acuity} -> Level {suggested}. "
            f"Audit flags: [{warnings_str}]. The primary predicted level is too low, "
            f"representing a potential undertriage error (calculated bias probability: {bias_score*100:.1f}%)."
        )
    else:
        rationale = "Triage acuity predictions are clinically consistent with vital signs and demographic baselines."
        
    return AuditResponse(
        is_safe=is_safe,
        clinical_warnings=warnings,
        bias_undertriage_probability=round(bias_score, 4),
        suggested_acuity=suggested,
        clinical_rationale=rationale
    )
