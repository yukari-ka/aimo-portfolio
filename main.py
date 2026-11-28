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

print("英検対策チャットボット")
print("終了するときは exit と入力してください")

while True:
    question = input("\n質問してください：")

    if question.lower() == "exit":
        print("終了します")
        break

    response = client.responses.create(
        model=deployment_name,
        input=f"""
あなたは英検2級対策専門の英語講師です。

対象者は高校生です。

以下のルールで回答してください。

・説明は分かりやすくする
・専門用語はできるだけ使わない
・英単語には日本語訳を付ける
・間違えやすいポイントも説明する
・例文を付ける
・必要に応じて4択問題を作る
・英検2級レベルを意識する
・学習意欲が上がるように励ましの言葉を入れる

質問：
{question}
"""
    )

    print("\n回答:")
    print(response.output_text)