import os
import streamlit as st
from openai import OpenAI

endpoint = os.environ.get("AZURE_OPENAI_ENDPOINT")
deployment_name = "gpt-4.1-mini"
api_key = os.environ.get("AZURE_OPENAI_API_KEY")

client = OpenAI(
    base_url=endpoint,
    api_key=api_key
)

response = client.responses.create(
    model=deployment_name,
    input="高校生向けの英検2級英単語クイズを3問作ってください。解説も付けてください。",
)

print(response.output_text)