
from langchain_google_genai import ChatGoogleGenerativeAI
from backend.config import GOOGLE_API_KEY

try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=GOOGLE_API_KEY,
        temperature=0
    )

    response = llm.invoke(
        "Explain UPI in two simple sentences."
    )

    print("Gemini API connected successfully!")
    print("\nAI Response:")
    print(response.content)

except Exception as e:
    print("Gemini API connection failed.")
    print(type(e).__name__)

