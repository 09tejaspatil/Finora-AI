
from langchain_google_genai import ChatGoogleGenerativeAI
from backend.config import GOOGLE_API_KEY

try:
    llm = ChatGoogleGenerativeAI(
        model="gemini-3.5-flash-lite",
        google_api_key=GOOGLE_API_KEY,
        max_retries=0
    )

    response = llm.invoke(
        "What is UPI? Explain in two simple sentences."
    )

    print("Gemini API connected successfully!")
    print("AI Response:")
    print(response.content)

except Exception as e:
    print("Gemini API connection failed.")
    print("Error Type:", type(e).__name__)
    print("Error Details:", str(e).replace(
        GOOGLE_API_KEY, "[HIDDEN]"
    ))
