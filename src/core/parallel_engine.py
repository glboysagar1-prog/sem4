import asyncio
import logging
from typing import List, Dict, Any, Callable

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ParallelEngine:
    """
    Handles the 'Fan-Out' part of the Parallel Synthesis architecture.
    Executes multiple LLM reasoning paths in parallel using asyncio.
    """
    def __init__(self, api_call_func: Callable):
        """
        :param api_call_func: A function that takes (prompt, system_prompt) and returns the AI response.
        """
        self.api_call_func = api_call_func

    async def generate_parallel_responses(self, user_input: str, personas: List[Dict[str, str]]) -> List[Dict[str, Any]]:
        """
        Launches multiple AI personas in parallel to analyze the same input.

        :param user_input: The student's answer or the complex problem.
        :param personas: A list of dicts containing {'name': '...', 'system_prompt': '...'}
        :return: A list of responses mapped to their persona names.
        """
        tasks = []
        for persona in personas:
            tasks.append(self._call_persona(persona, user_input))

        logger.info(f"Launching {len(tasks)} parallel reasoning paths...")
        results = await asyncio.gather(*tasks, return_exceptions=True)

        # Process results and handle potential API errors
        final_outputs = []
        for i, result in enumerate(results):
            persona_name = personas[i]['name']
            if isinstance(result, Exception):
                logger.error(f"Error in persona {persona_name}: {result}")
                final_outputs.append({"persona": persona_name, "output": f"Error: {str(result)}", "success": False})
            else:
                final_outputs.append({"persona": persona_name, "output": result, "success": True})

        return final_outputs

    async def _call_persona(self, persona: Dict[str, str], user_input: str) -> str:
        """
        Internal wrapper to call the API function.
        """
        # We assume the provided api_call_func is already async or wrapped in run_in_executor
        return await self.api_call_func(persona['system_prompt'], user_input)

# Example usage (for testing):
# async def mock_api(sys, user):
#     await asyncio.sleep(1) # Simulate API latency
#     return f"Response for {sys} to {user}"
#
# async def main():
#     engine = ParallelEngine(mock_api)
#     personas = [
#         {"name": "Strict", "system_prompt": "Be strict"},
#         {"name": "Lenient", "system_prompt": "Be lenient"}
#     ]
#     print(await engine.generate_parallel_responses("Test Input", personas))
#
# asyncio.run(main())
