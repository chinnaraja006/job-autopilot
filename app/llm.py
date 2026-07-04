import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI

load_dotenv()
API_KEY=os.getenv("OPENROUTER_API_KEY")
MODEL=os.getenv("OPENROUTER_MODEL")

def get_llm():
    return ChatOpenAI(
        model=MODEL,
        api_key=API_KEY,
        base_url="https://openrouter.ai/api/v1",
        max_tokens=800

    )
if __name__=="__main__":
    llm=get_llm()
    response=llm.invoke("Say Hello.")
    print(response.content)