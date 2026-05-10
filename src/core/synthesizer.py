from typing import List, Dict, Any

class GTSynthesizer:
    """
    Handles the 'Gather' part of the Parallel Synthesis architecture.
    Merges multiple reasoning paths into one high-quality GTU-standard output.
    """

    def __init__(self, api_call_func):
        """
        :param api_call_func: A function that takes (system_prompt, user_prompt) and returns the AI response.
        """
        self.api_call_func = api_call_func

    def get_personas(self) -> List[Dict[str, str]]:
        """
        Returns the core persona configurations for GTU grading.
        """
        return [
            {
                "name": "Strict Examiner",
                "system_prompt": (
                    "You are a Senior GTU External Examiner. You follow the marking scheme strictly. "
                    "Focus on key technical terms and required definitions. If a key term is missing, "
                    "deduct marks. Do not give credit for vague descriptions."
                )
            },
            {
                "name": "Logic Specialist",
                "system_prompt": (
                    "You are an Engineering Logic Expert. Your goal is to evaluate the conceptual flow "
                    "and mathematical correctness of the answer. Check if the derivation steps are logical "
                    "and if the final result is correct. Reward correct logic even if the final answer "
                    "has a minor calculation error."
                )
            },
            {
                "name": "Student Advocate",
                "system_prompt": (
                    "You are a Student Support Tutor. Your goal is to find every possible point of "
                    "partial credit. Look for 'attempt marks' and identify where the student has the right "
                    "idea but expressed it poorly. Ensure the student isn't unfairly penalized for "
                    "handwriting or phrasing if the technical core is correct."
                )
            }
        ]

    async def synthesize_final_answer(self, user_input: str, parallel_results: List[Dict[str, Any]]) -> str:
        """
        Merges parallel reasoning paths into a single robust response.
        """
        # Format the results for the judge
        evidence_block = "\n\n".join([
            f"--- {res['persona']} ---\n{res['output']}"
            for res in parallel_results if res.get('success', True)
        ])

        synthesis_prompt = (
            f"USER QUESTION/ANSWER:\n{user_input}\n\n"
            f"EXAMINER PERSPECTIVES:\n{evidence_block}\n\n"
            "TASK:\n"
            "As the Final Judge, synthesize these three perspectives into one definitive GTU grade and feedback.\n"
            "1. RESOLVE CONFLICTS: If the Logic Specialist finds a correct derivation but the Strict Examiner "
            "marks it wrong due to a missing keyword, prioritize the logic but note the missing keyword.\n"
            "2. CALCULATE FINAL GRADE: provide a final mark (e.g., 5/7) based on the consensus.\n"
            "3. ACTIONABLE FEEDBACK: Provide 3 specific points the student must improve to get full marks.\n"
            "Format the output as: [Final Grade] -> [Justification] -> [Required Improvements]."
        )

        judge_system_prompt = (
            "You are the Final Judge of the GTU Parallel Synthesis System. Your role is to perform "
            "Consensus Merging and Conflict Resolution. You prioritize technical accuracy and "
            "GTU marking guidelines above all else."
        )

        return await self.api_call_func(judge_system_prompt, synthesis_prompt)

# Example integration:
# async def main():
#     synth = GTSynthesizer(mock_api)
#     results = [
#         {"persona": "Strict", "output": "2/7 - Missing keywords", "success": True},
#         {"persona": "Logic", "output": "6/7 - Logic is perfect", "success": True},
#         {"persona": "Advocate", "output": "4/7 - Good attempt", "success": True},
#     ]
#     final = await synth.synthesize_final_answer("What is a CPU?", results)
#     print(final)
