import os
import pandas as pd
from ragas import evaluate
#from ragas.metrics.collections import ContextPrecision, ContextRecall, Faithfulness, AnswerRelevancy
from ragas.metrics import context_precision, context_recall, faithfulness, answer_relevancy
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from datasets import Dataset
import time
import json
import sys
from langchain_community.embeddings import HuggingFaceEmbeddings

sys.path.insert(1,os.getcwd())
from rag_pipeline import run_rag_for_eval

load_dotenv(r"C:\Users\shiva\OneDrive\Desktop\Git_Pro\MarketEye\.env")
key=os.getenv("API-KEY")

llm=ChatGoogleGenerativeAI(
    model="gemini-3.1-pro-preview",
    api_key=key,
    temperature=0,
    convert_system_message_to_human=True
)

embeddings = HuggingFaceEmbeddings(
    model_name="intfloat/e5-base-v2"
)

def run_rag_pipeline():
    pass

def build_eval_dataset(ideas):
    data={
        "question": [],
        "answer": [],
        "contexts": []
    }

    trace_logs=[]
    for idea_json in ideas:
        print("Processing idea:", idea_json['idea_raw'])
        result=run_rag_for_eval(idea_json)
        
        answer = result["answer"]
        contexts = result["contexts"]
        metadata = result["metadata"]
        
        data["question"].append(idea_json["idea_raw"])
        data["answer"].append(answer)
        data["contexts"].append(contexts)

        trace_logs.append({
            "idea": idea_json,
            "query": metadata["query"],
            "category": metadata["category"],
            "answer": answer,
            "contexts": contexts,
            "num_contexts": len(contexts),
            "source_counts": metadata["source_counts"]
        })

        time.sleep(1)

    with open("rag_trace_logs.json", "w") as f:
        json.dump(trace_logs, f, indent=2)

    return Dataset.from_dict(data)

def evaluate_rag(dataset):
    result=evaluate(
        dataset,
        metrics=[
            faithfulness,
            answer_relevancy
            ],
        llm=llm,
        embeddings=embeddings
    )
    return result

def run_full_evaluation():
    idea_files=["./Ideas/idea1.json"]
    ideas=[]
    for path in idea_files:
        with open(path, "r") as f:
            ideas.append(json.load(f))
    
    dataset=build_eval_dataset(ideas)
    results=evaluate_rag(dataset)
    df=results.to_pandas()
    print(df)
    df.to_csv("rag_evaluation_results.csv", index=False)
    return df


if __name__=="__main__":
    run_full_evaluation()