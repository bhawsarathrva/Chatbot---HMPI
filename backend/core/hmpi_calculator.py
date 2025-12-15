from typing import Dict, Optional, List
from config import settings
import logging

logger = logging.getLogger(__name__)

class HMPICalculator:
    """Heavy Metal Pollution Index Calculator"""
    
    def __init__(self):
        self.standards = settings.METAL_STANDARDS
        self.thresholds = settings.HMPI_THRESHOLDS
    
    def calculate_hmpi(
        self,
        metal_concentrations: Dict[str, float],
        weights: Optional[Dict[str, float]] = None
    ) -> Dict:
        """
        Calculate Heavy Metal Pollution Index (HMPI)
        
        Args:
            metal_concentrations: Dict of metal names and their concentrations (µg/L)
            weights: Optional dict of metal weights (default: equal weights = 1)
        
        Returns:
            Dict with HMPI value, classification, and individual indices
        """
        if weights is None:
            weights = {metal: 1.0 for metal in metal_concentrations.keys()}
        
        hmpi_sum = 0
        total_weight = 0
        individual_indices = {}
        metals_exceeding = []
        
        for metal, concentration in metal_concentrations.items():
            metal_lower = metal.lower()
            
            if metal_lower not in self.standards:
                logger.warning(f"Metal '{metal}' not in standards, skipping")
                continue
            
            # Get weight and standard
            Wi = weights.get(metal, 1.0)
            Si = self.standards[metal_lower]
            
            # Calculate sub-index Qi = (Ci / Si) × 100
            Qi = (concentration / Si) * 100
            
            # Calculate weighted index Hi = Wi × Qi
            Hi = Wi * Qi
            
            hmpi_sum += Hi
            total_weight += Wi
            individual_indices[metal] = round(Qi, 2)
            
            # Track metals exceeding standards
            if concentration > Si:
                metals_exceeding.append({
                    "metal": metal,
                    "concentration": concentration,
                    "standard": Si,
                    "ratio": round(concentration / Si, 2)
                })
        
        # Calculate final HMPI
        hmpi_value = hmpi_sum / total_weight if total_weight > 0 else 0
        
        # Classify water quality
        classification = self._classify_hmpi(hmpi_value)
        
        return {
            "hmpi_value": round(hmpi_value, 2),
            "classification": classification,
            "individual_indices": individual_indices,
            "metals_exceeding_standards": metals_exceeding,
            "total_metals_analyzed": len(individual_indices)
        }
    
    def calculate_hei(self, metal_concentrations: Dict[str, float]) -> float:
        """
        Calculate Heavy Metal Evaluation Index (HEI)
        
        Formula: HEI = Σ(Ci / Si)
        
        Args:
            metal_concentrations: Dict of metal names and concentrations
        
        Returns:
            HEI value
        """
        hei_sum = 0
        
        for metal, concentration in metal_concentrations.items():
            metal_lower = metal.lower()
            
            if metal_lower in self.standards:
                Si = self.standards[metal_lower]
                hei_sum += concentration / Si
        
        return round(hei_sum, 2)
    
    def calculate_cd(self, metal_concentrations: Dict[str, float]) -> float:
        """
        Calculate Contamination Degree (CD)
        
        Formula: CD = Σ(Ci / Si - 1)
        
        Args:
            metal_concentrations: Dict of metal names and concentrations
        
        Returns:
            CD value
        """
        cd_sum = 0
        
        for metal, concentration in metal_concentrations.items():
            metal_lower = metal.lower()
            
            if metal_lower in self.standards:
                Si = self.standards[metal_lower]
                cd_sum += (concentration / Si) - 1
        
        return round(cd_sum, 2)
    
    def calculate_all_indices(
        self,
        metal_concentrations: Dict[str, float],
        weights: Optional[Dict[str, float]] = None
    ) -> Dict:
        """
        Calculate all pollution indices (HMPI, HEI, CD)
        
        Args:
            metal_concentrations: Dict of metal names and concentrations
            weights: Optional weights for HMPI calculation
        
        Returns:
            Dict with all indices and analysis
        """
        hmpi_result = self.calculate_hmpi(metal_concentrations, weights)
        hei = self.calculate_hei(metal_concentrations)
        cd = self.calculate_cd(metal_concentrations)
        
        # Overall risk assessment
        risk_level = self._assess_risk_level(
            hmpi_result["hmpi_value"],
            hei,
            cd,
            len(hmpi_result["metals_exceeding_standards"])
        )
        
        return {
            "hmpi": hmpi_result,
            "hei": {
                "value": hei,
                "classification": self._classify_hei(hei)
            },
            "cd": {
                "value": cd,
                "classification": self._classify_cd(cd)
            },
            "risk_assessment": {
                "risk_level": risk_level,
                "metals_of_concern": hmpi_result["metals_exceeding_standards"],
                "treatment_required": hmpi_result["hmpi_value"] >= self.thresholds["moderate"]
            }
        }
    
    def _classify_hmpi(self, hmpi_value: float) -> str:
        """Classify HMPI value"""
        if hmpi_value < self.thresholds["safe"]:
            return "Safe"
        elif hmpi_value < self.thresholds["moderate"]:
            return "Moderate"
        elif hmpi_value < self.thresholds["unsafe"]:
            return "Unsafe"
        else:
            return "Critical"
    
    def _classify_hei(self, hei_value: float) -> str:
        """Classify HEI value"""
        if hei_value < 10:
            return "Low pollution"
        elif hei_value < 20:
            return "Medium pollution"
        else:
            return "High pollution"
    
    def _classify_cd(self, cd_value: float) -> str:
        """Classify CD value"""
        if cd_value < 1:
            return "Low contamination"
        elif cd_value < 3:
            return "Moderate contamination"
        else:
            return "High contamination"
    
    def _assess_risk_level(
        self,
        hmpi: float,
        hei: float,
        cd: float,
        exceeding_count: int
    ) -> str:
        """
        Assess overall risk level based on multiple indices
        
        Args:
            hmpi: HMPI value
            hei: HEI value
            cd: CD value
            exceeding_count: Number of metals exceeding standards
        
        Returns:
            Risk level: Low, Medium, High, or Critical
        """
        risk_score = 0
        
        # HMPI contribution
        if hmpi >= self.thresholds["unsafe"]:
            risk_score += 3
        elif hmpi >= self.thresholds["moderate"]:
            risk_score += 2
        elif hmpi >= self.thresholds["safe"]:
            risk_score += 1
        
        # HEI contribution
        if hei >= 20:
            risk_score += 2
        elif hei >= 10:
            risk_score += 1
        
        # CD contribution
        if cd >= 3:
            risk_score += 2
        elif cd >= 1:
            risk_score += 1
        
        # Exceeding metals contribution
        if exceeding_count >= 5:
            risk_score += 2
        elif exceeding_count >= 3:
            risk_score += 1
        
        # Classify based on total risk score
        if risk_score >= 7:
            return "Critical"
        elif risk_score >= 5:
            return "High"
        elif risk_score >= 3:
            return "Medium"
        else:
            return "Low"
    
    def get_recommendations(self, indices: Dict) -> List[str]:
        """
        Get recommendations based on calculated indices
        
        Args:
            indices: Dict with all calculated indices
        
        Returns:
            List of recommendation strings
        """
        recommendations = []
        
        hmpi_value = indices["hmpi"]["hmpi_value"]
        risk_level = indices["risk_assessment"]["risk_level"]
        metals_of_concern = indices["risk_assessment"]["metals_of_concern"]
        
        # General recommendations based on HMPI
        if hmpi_value < self.thresholds["safe"]:
            recommendations.append("Water quality is acceptable for drinking purposes.")
            recommendations.append("Continue regular monitoring to maintain quality.")
        elif hmpi_value < self.thresholds["moderate"]:
            recommendations.append("Water requires basic treatment before consumption.")
            recommendations.append("Install household water filters (RO/UV).")
            recommendations.append("Increase monitoring frequency to monthly.")
        elif hmpi_value < self.thresholds["unsafe"]:
            recommendations.append("Water is unsuitable for drinking without extensive treatment.")
            recommendations.append("Implement advanced treatment systems (RO + UV + Activated Carbon).")
            recommendations.append("Conduct weekly water quality monitoring.")
            recommendations.append("Provide alternative safe water sources to residents.")
        else:
            recommendations.append("CRITICAL: Water should not be used for any purpose without comprehensive treatment.")
            recommendations.append("Immediate intervention required - provide emergency water supply.")
            recommendations.append("Conduct source investigation to identify contamination origin.")
            recommendations.append("Implement remediation measures at the source.")
        
        # Specific metal recommendations
        if metals_of_concern:
            recommendations.append(f"\nMetals requiring immediate attention:")
            for metal_info in metals_of_concern[:3]:  # Top 3 concerning metals
                metal = metal_info["metal"]
                ratio = metal_info["ratio"]
                
                if metal.lower() == "arsenic":
                    recommendations.append(f"- Arsenic ({ratio}x standard): Use arsenic removal filters, investigate geological sources.")
                elif metal.lower() == "lead":
                    recommendations.append(f"- Lead ({ratio}x standard): Check plumbing systems, use lead-specific filters.")
                elif metal.lower() == "cadmium":
                    recommendations.append(f"- Cadmium ({ratio}x standard): Investigate industrial sources, use ion exchange treatment.")
                elif metal.lower() == "chromium":
                    recommendations.append(f"- Chromium ({ratio}x standard): Check for industrial discharge, use chemical reduction treatment.")
                else:
                    recommendations.append(f"- {metal.capitalize()} ({ratio}x standard): Requires specific treatment protocol.")
        
        # Risk-based recommendations
        if risk_level in ["High", "Critical"]:
            recommendations.append("\nUrgent Actions:")
            recommendations.append("- Notify local health authorities immediately")
            recommendations.append("- Conduct health screening for exposed population")
            recommendations.append("- Establish regular water quality surveillance program")
        
        return recommendations

# Create singleton instance
hmpi_calculator = HMPICalculator()
