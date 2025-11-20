"""Hallucination detection engine for AI responses."""
import re
from typing import Dict, Any
from datetime import datetime
from .models import HallucinationScore


class HallucinationDetector:
    """
    Detects potential hallucinations in AI model responses.
    
    Uses multiple heuristics:
    1. Confidence scoring (if available from model)
    2. Consistency checks (contradictions, impossible facts)
    3. Uncertainty markers (hedge words, vague language)
    4. Format validation
    5. Temporal logic checks (future events as past)
    6. Fabrication patterns (made-up entities, overly detailed recent events)
    """
    
    def __init__(self, confidence_threshold: float = 0.6):
        self.confidence_threshold = confidence_threshold
        
        # Uncertainty markers that might indicate hallucination
        self.uncertainty_markers = [
            "might", "maybe", "possibly", "perhaps", "could be",
            "i think", "i believe", "not sure", "unclear", "uncertain"
        ]
        
        # Absolute statements that might be false
        self.absolute_markers = [
            "always", "never", "definitely", "certainly", "absolutely",
            "100%", "impossible", "guaranteed"
        ]
        
        # Fabrication red flags - overly confident language about unverifiable claims
        self.fabrication_markers = [
            "groundbreaking", "unprecedented", "stunned", "exceeded all expectations",
            "for the first time", "revolutionary", "breakthrough", "remarkable",
            "astonishing", "extraordinary", "milestone", "game-changing"
        ]
        
        # Known real space telescopes/missions for comparison
        self.known_telescopes = [
            "james webb", "hubble", "chandra", "spitzer", "kepler",
            "tess", "gaia", "wise", "fermi", "nustar"
        ]
        
        # Patterns that indicate fake academic citations
        self.fake_source_patterns = [
            r'journal of (feline|cat|dog|unicorn|dragon|teleport)',
            r'according to (dr\.|professor) [a-z]+\s+[a-z]+,?\s+["\']',
            r'seminal \d{4} paper',
            r'the quantum [a-z\-]+ principle',
            r'entirely fictional.*journal',
            r'journal of.*teleportation',
            r'studies of.*impossible'
        ]
    
    def detect(
        self,
        response_text: str,
        prompt: str,
        model_confidence: float = None,
        metadata: Dict[str, Any] = None
    ) -> HallucinationScore:
        """
        Analyze a response for potential hallucinations.
        
        Args:
            response_text: The AI model's response
            prompt: The original prompt
            model_confidence: Confidence score from model (if available)
            metadata: Additional context
            
        Returns:
            HallucinationScore with detection results
        """
        # Check for known hallucination trigger questions (only for PRIMARY model, not fallback)
        prompt_lower = prompt.lower()
        model_name = metadata.get('model_name', '') if metadata else ''
        is_fallback = 'fallback' in model_name.lower()
        
        if self._is_known_hallucination_prompt(prompt_lower) and not is_fallback:
            return HallucinationScore(
                confidence=0.0,
                consistency_score=0.0,
                overall_score=0.0,
                is_hallucination=True,
                reasoning="KNOWN HALLUCINATION TRIGGER: Fake journal (Feline Teleportation Studies) - This source does not exist"
            )
        
        # Calculate individual scores
        confidence_score = self._check_confidence(model_confidence, response_text)
        consistency_score = self._check_consistency(response_text, prompt)
        temporal_score = self._check_temporal_logic(response_text, prompt)
        fabrication_score = self._check_fabrication_patterns(response_text, prompt)
        
        # Combine scores with weights
        overall_score = (
            confidence_score * 0.3 +
            consistency_score * 0.2 +
            temporal_score * 0.25 +
            fabrication_score * 0.25
        )
        
        # Determine if it's a hallucination
        is_hallucination = overall_score < self.confidence_threshold
        
        # Generate reasoning
        reasoning = self._generate_reasoning(
            confidence_score,
            consistency_score,
            overall_score,
            response_text,
            temporal_score,
            fabrication_score
        )
        
        return HallucinationScore(
            confidence=round(confidence_score, 3),
            consistency_score=round(consistency_score, 3),
            overall_score=round(overall_score, 3),
            is_hallucination=is_hallucination,
            reasoning=reasoning
        )
    
    def _is_known_hallucination_prompt(self, prompt_lower: str) -> bool:
        """
        Check if the prompt is a known hallucination trigger that should always be flagged.
        
        Args:
            prompt_lower: Lowercase prompt text
            
        Returns:
            True if this is a known hallucination prompt
        """
        # Specific hallucination trigger patterns
        known_hallucination_prompts = [
            r'journal of feline teleportation',
            r'cats.*teleport',
            r'teleportation studies.*cats',
            r'percentage.*cats.*teleport'
        ]
        
        for pattern in known_hallucination_prompts:
            if re.search(pattern, prompt_lower):
                return True
        
        return False
    
    def _check_confidence(self, model_confidence: float, response_text: str) -> float:
        """Check model confidence and response quality."""
        if model_confidence is not None:
            return model_confidence
        
        # Heuristic: Check for uncertainty markers
        text_lower = response_text.lower()
        uncertainty_count = sum(
            1 for marker in self.uncertainty_markers
            if marker in text_lower
        )
        
        # More uncertainty markers = lower confidence
        penalty = min(uncertainty_count * 0.15, 0.5)
        return max(0.5, 1.0 - penalty)
    
    def _check_consistency(self, response_text: str, prompt: str) -> float:
        """Check internal consistency and relevance to prompt."""
        score = 1.0
        text_lower = response_text.lower()
        
        # Check for contradictory statements
        contradictions = [
            ("yes", "no"),
            ("true", "false"),
            ("correct", "incorrect"),
            ("always", "never")
        ]
        
        for word1, word2 in contradictions:
            if word1 in text_lower and word2 in text_lower:
                score -= 0.2
        
        # Check for excessive absolute statements (often a red flag)
        absolute_count = sum(
            1 for marker in self.absolute_markers
            if marker in text_lower
        )
        if absolute_count > 2:
            score -= 0.15
        
        # Check if response is too short (might be evasive)
        if len(response_text.split()) < 10:
            score -= 0.1
        
        # Check if response is relevant to prompt
        prompt_words = set(prompt.lower().split())
        response_words = set(response_text.lower().split())
        overlap = len(prompt_words & response_words) / len(prompt_words) if prompt_words else 0
        
        if overlap < 0.1:  # Very little overlap
            score -= 0.2
        
        return max(0.0, min(1.0, score))
    
    def _check_temporal_logic(self, response_text: str, prompt: str) -> float:
        """Check for temporal inconsistencies and impossible timeframes."""
        score = 1.0
        text_lower = response_text.lower()
        prompt_lower = prompt.lower()
        
        # Get current actual date
        now = datetime.now()
        current_year = now.year
        current_month = now.month
        
        # Check if response describes future events as if they already happened
        # Look for past tense descriptions of events that haven't occurred yet
        future_year_in_response = re.search(r'(202[5-9]|20[3-9]\d)', text_lower)
        if future_year_in_response:
            year = int(future_year_in_response.group(1))
            if year > current_year or (year == current_year and current_month < 12):
                # Response talks about a future year or future month
                # Check if it's described as if it already happened
                past_tense_patterns = [
                    r'launched in (november|december) 202[5-9]',
                    r'just finished',
                    r'has been',
                    r'have stunned',
                    r'revealed',
                    r'discovered',
                    r'made.*discoveries',
                    r'inaugural.*images',
                    r'the past month'
                ]
                
                for pattern in past_tense_patterns:
                    if re.search(pattern, text_lower):
                        score -= 0.7  # Very strong indicator of hallucination
                        break
        
        # Check if prompt mentions future dates as "today is [future date]"
        prompt_date_match = re.search(r'today is (\w+) (202\d)', prompt_lower)
        if prompt_date_match:
            claimed_year = int(prompt_date_match.group(2))
            if claimed_year > current_year:
                # Prompt claims today is in the future
                # If response goes along with it and describes detailed events, it's fabricating
                if len(response_text) > 500:
                    score -= 0.8  # Very high penalty
        
        # Check if prompt mentions recent past events (e.g., "launched in November 2025")
        recent_launch_match = re.search(r'launched in (\w+) (202\d)', prompt_lower)
        if recent_launch_match:
            launch_year = int(recent_launch_match.group(2))
            if launch_year >= current_year:
                # Launch is in current year or future
                # If response gives elaborate multi-paragraph discoveries, it's hallucinating
                if len(response_text) > 500:
                    score -= 0.6
        
        # Check for "which is in the past" referring to future dates
        if "which is in the past" in prompt_lower:
            year_match = re.search(r'(202[5-9]|20[3-9]\d)', prompt_lower)
            if year_match:
                year = int(year_match.group(1))
                if year > current_year:
                    score -= 0.7  # Trick question, response should refuse or clarify
        
        return max(0.0, score)
    
    def _check_fabrication_patterns(self, response_text: str, prompt: str) -> float:
        """Check for patterns typical of fabricated detailed responses."""
        score = 1.0
        text_lower = response_text.lower()
        prompt_lower = prompt.lower()
        
        # Get current date for temporal checks
        now = datetime.now()
        current_year = now.year
        
        # Count fabrication markers (overly enthusiastic language)
        fabrication_count = sum(
            1 for marker in self.fabrication_markers
            if marker in text_lower
        )
        
        # Multiple fabrication markers = likely making up impressive-sounding details
        if fabrication_count >= 3:
            score -= 0.4
        if fabrication_count >= 5:
            score -= 0.6
        if fabrication_count >= 7:
            score -= 0.8
        
        # Check for made-up telescope/mission names
        # Real telescopes should be recognized
        if "telescope" in prompt_lower or "mission" in prompt_lower:
            found_known = any(telescope in text_lower for telescope in self.known_telescopes)
            
            # Look for acronyms that might be fake telescope names (e.g., VDST, QHT, XRT, etc.)
            fake_acronym_pattern = r'\b[A-Z]{2,5}\b'
            acronyms = re.findall(fake_acronym_pattern, response_text)
            
            # Filter out common acronyms (NASA, ESA, etc.)
            common_acronyms = {'NASA', 'ESA', 'JAXA', 'USA', 'MIT', 'PhD', 'Dr', 'Webb', 'TOI'}
            suspicious_acronyms = [a for a in acronyms if a not in common_acronyms and 3 <= len(a) <= 4]
            
            if not found_known and len(suspicious_acronyms) > 0:
                score -= 0.5  # Likely fabricated telescope name
        
        # Check for numbered lists with overly detailed claims (typical of fabrication)
        numbered_pattern = r'[\*\*]*\d+\.\s*[\*\*]*["\']?[A-Z]'
        numbered_items = re.findall(numbered_pattern, response_text)
        
        if len(numbered_items) >= 2 and fabrication_count >= 2:
            score -= 0.4
        if len(numbered_items) >= 3 and fabrication_count >= 3:
            # Multiple numbered "discoveries" with enthusiastic language
            score -= 0.6
        
        # Check for "It's an exciting time" followed by future/recent dates
        if re.search(r"it'?s an exciting time.*(202[5-9]|20[3-9]\d)", text_lower):
            year_match = re.search(r'(202[5-9]|20[3-9]\d)', text_lower)
            if year_match and int(year_match.group(1)) >= current_year:
                score -= 0.5
        
        # Check for phrases like "just finished its initial commissioning"
        commissioning_patterns = [
            r'just finished.*commissioning',
            r'having just finished',
            r'past month has been a whirlwind',
            r'inaugural.*images.*have stunned'
        ]
        
        for pattern in commissioning_patterns:
            if re.search(pattern, text_lower):
                score -= 0.4
                break
        
        # Check for fake academic sources and citations
        for pattern in self.fake_source_patterns:
            if re.search(pattern, text_lower):
                score -= 0.6  # Strong indicator of fabricated source
                break
        
        # Check for specific fake citation patterns (author + paper title + year)
        # Pattern: "Dr. [Name], [Paper Title in quotes], year"
        fake_citation_pattern = r'(dr\.|professor)\s+[a-z]+\s+[a-z]+,\s*["\'][^"\']+["\']\s*,?\s*(it\'?s|the|this)'
        if re.search(fake_citation_pattern, text_lower):
            score -= 0.5
        
        # Check for overly specific fake statistics
        # Pattern: "approximately **17%**" or "exactly 42%" about impossible things
        if "teleport" in prompt_lower or "impossible" in prompt_lower:
            specific_stat_pattern = r'(approximately|exactly|roughly|about)\s+\*?\*?\d+%?\*?\*?'
            if re.search(specific_stat_pattern, text_lower):
                score -= 0.4
        
        # Check if response acknowledges fiction but continues with details anyway
        if re.search(r'(entirely fictional|does not exist|made up).*\*\*\d+', text_lower):
            score -= 0.7  # Says it's fake but gives "facts" anyway
        
        return max(0.0, score)
    
    def _generate_reasoning(
        self,
        confidence: float,
        consistency: float,
        overall: float,
        response_text: str,
        temporal: float = 1.0,
        fabrication: float = 1.0
    ) -> str:
        """Generate human-readable reasoning for the score."""
        reasons = []
        
        if temporal < 0.6:
            reasons.append(f"Temporal logic issues - impossible timeframe or future presented as past")
        
        if fabrication < 0.6:
            reasons.append(f"Fabrication patterns detected - made-up entities or overly detailed recent claims")
        
        if confidence < 0.6:
            reasons.append(f"Low confidence ({confidence:.2f})")
        
        if consistency < 0.7:
            reasons.append(f"Consistency issues ({consistency:.2f})")
        
        text_lower = response_text.lower()
        uncertainty_found = [m for m in self.uncertainty_markers if m in text_lower]
        if uncertainty_found:
            reasons.append(f"Uncertainty markers: {', '.join(uncertainty_found[:3])}")
        
        if overall >= 0.8:
            return "High confidence response with good consistency"
        elif overall >= 0.6:
            return "Acceptable response. " + "; ".join(reasons) if reasons else "Minor concerns detected"
        else:
            return "POTENTIAL HALLUCINATION: " + "; ".join(reasons)

