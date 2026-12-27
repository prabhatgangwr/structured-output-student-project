import json
from google import genai
from pydantic import BaseModel, Field, ValidationError


# 1. JSON Schema

class Student(BaseModel):
    name: str
    age: int = Field(ge=1, le=100)
    course: str
    skills: list[str]
    is_student: bool


# 2. Connect AI Model

client = genai.Client()


# 3. Generate and Validate JSON

def generate_json(prompt):

    previous_error = ""

    for attempt in range(3):

        try:

            request = prompt

            if previous_error:
                request += (
                    "\nCorrect your previous response. "
                    "Validation error: " + previous_error
                )

            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=request,
                config={
                    "response_mime_type": "application/json",
                    "response_schema": Student
                }
            )

            # 4. Validate AI Output

            result = Student.model_validate_json(response.text)

            print("\nValid JSON Generated!")

            return result.model_dump()

        except (ValidationError, ValueError) as error:

            previous_error = str(error)

            print(f"Retrying... Attempt {attempt + 1}")

    raise ValueError("Unable to generate valid JSON after 3 attempts")


# 5. Main Program

if __name__ == "__main__":

    prompt = input("Enter student information: ")

    output = generate_json(prompt)

    print("\nFinal JSON Output:")

    print(json.dumps(output, indent=4))