'''from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
from datasets import Dataset
import json
import os
import sys
from langchain_community.embeddings import HuggingFaceEmbeddings
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
from rag_pipeline1 import detect_category, build_search_query, retrieve_products, group_by_product, build_product_profiles, rank_products, generate_report_for_eval

load_dotenv()
key=os.getenv("API-KEY")

llm=ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    api_key=key,
    temperature=0,
    convert_system_message_to_human=True
)

embeddings = HuggingFaceEmbeddings(
    model_name="intfloat/e5-base-v2"
)

def extract_text_answer(report):
    try:
        data = json.loads(report)

        text = []

        # Top competitors (limit strongly)
        for comp in data.get("top_competitors", [])[:2]:
            name = comp.get("product_name", "")
            features = ", ".join(comp.get("key_features", [])[:2])
            text.append(f"{name} offers {features}.")

        # Market gaps (short)
        gaps = data.get("market_gap_analysis", {}).get("existing_gaps", [])
        if gaps:
            text.append("Market gap: " + gaps[0])

        # Feasibility (very short)
        feas = data.get("feasibility_analysis", {}).get("reasoning", "")
        if feas:
            text.append(feas[:150])

        final_text = " ".join(text)

        return final_text[:600]  # 🔥 HARD LIMIT

    except Exception:
        return str(report)[:600]
    
def clean_contexts(ranked, max_products=3):
    contexts = []

    for product, profile, score in ranked[:max_products]:

        specs = profile.get("specs", {})

        # ✅ Clean structured context
        battery = specs.get("battery_capacity", "")
        price = specs.get("price_rs", "")

        if battery or price:
            contexts.append(
                f"{product} has {battery} battery and price {price} INR"
            )

        # ✅ Only 1 SHORT review
        for review in profile.get("reviews", [])[:1]:
            text = review.get("text", "").strip()

            # ❌ remove garbage
            if not text or text == "{}":
                continue

            # ❌ remove long transcripts
            if len(text) > 200:
                text = text[:200]

            contexts.append(text)

    # 🔥 FINAL CLEANUP
    contexts = [
        c for c in contexts
        if c and c != "{}" and len(c.strip()) > 20
    ]

    # 🔥 HARD LIMIT (critical for Ragas)
    contexts = contexts[:8]

    if not contexts:
        contexts = ["Battery information unavailable"]

    return contexts

def run_rag_for_eval_clean(idea_json):
    constraints = idea_json['constraints']
    category = detect_category(idea_json)
    query = build_search_query(idea_json)

    a_docs, y_docs, s_docs = retrieve_products(query, category)

    grouped = group_by_product(a_docs, y_docs, s_docs)
    profiles = build_product_profiles(grouped)
    ranked = rank_products(profiles, constraints)

    report, _ = generate_report_for_eval(ranked, idea_json)

    answer = extract_text_answer(report)
    contexts = clean_contexts(ranked)

    # 🔥 DEBUG (VERY IMPORTANT)
    print("\n===== DEBUG SAMPLE =====")
    print("Answer:", answer)
    print("Contexts:", contexts)

    return {
        "question": idea_json["idea_raw"],
        "answer": answer,
        "contexts": contexts
    }

def build_eval_dataset(ideas):
    data = {
        "question": [],
        "answer": [],
        "contexts": []
    }

    for idea_json in ideas:
        result = run_rag_for_eval_clean(idea_json)

        # 🔥 Skip bad samples
        if not result["answer"] or not result["contexts"]:
            print("⚠️ Skipping invalid sample")
            continue

        if len(result["contexts"]) < 2:
            print("⚠️ Too few contexts, skipping")
            continue

        data["question"].append(result["question"])
        data["answer"].append(result["answer"])
        data["contexts"].append(result["contexts"])

    return Dataset.from_dict(data)

def evaluate_rag(dataset, llm, embeddings):
    if len(dataset) == 0:
        raise ValueError("No valid samples to evaluate")

    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy],
        llm=llm,
        embeddings=embeddings
    )
    return result

def run_full_evaluation(idea_files):

    ideas = []
    for path in idea_files:
        with open(path, "r") as f:
            ideas.append(json.load(f))

    dataset = build_eval_dataset(ideas)

    print("Sample input to Ragas:")
    print(dataset[0])  # DEBUG

    results = evaluate_rag(dataset, llm, embeddings)

    df = results.to_pandas()

    print("\n=== Evaluation Results ===")
    print(df)

    df.to_csv("rag_evaluation_results1.csv", index=False)

    return df

if __name__ == "__main__":
    ideas_all=[]
    for ctr in range(2,11):
        idea_file= f"./Ideas/idea{ctr}.json"
        ideas_all.append(idea_file)
    run_full_evaluation(ideas_all)'''

##
from ragas import evaluate
from ragas.metrics import faithfulness, answer_relevancy
from datasets import Dataset
import json
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_community.embeddings import HuggingFaceEmbeddings

from rag_pipeline1 import (
    detect_category,
    build_search_query,
    retrieve_products,
    group_by_product,
    build_product_profiles,
    rank_products,
    generate_report_for_eval
)

#Setup
load_dotenv()
key = os.getenv("API-KEY1")

llm = ChatGoogleGenerativeAI(
    model="gemini-2.5-flash-lite",
    google_api_key=key,
    temperature=0
)

embeddings = HuggingFaceEmbeddings(
    model_name="intfloat/e5-base-v2"
)

#Extract Answer
def extract_text_answer(report):
    try:
        data = json.loads(report)

        text = []

        for comp in data.get("top_competitors", [])[:2]:
            name = comp.get("product_name", "")
            features = ", ".join(comp.get("key_features", [])[:2])
            text.append(f"{name} offers {features}.")

        gaps = data.get("market_gap_analysis", {}).get("existing_gaps", [])
        if gaps:
            text.append("Market gap: " + gaps[0])

        feas = data.get("feasibility_analysis", {}).get("reasoning", "")
        if feas:
            text.append(feas[:120])

        return " ".join(text)[:500]

    except Exception:
        return str(report)[:500]


#Extract Context
def clean_contexts(ranked, max_products=3):
    contexts = []

    for product, profile, _ in ranked[:max_products]:

        specs = profile.get("specs", {})
        battery = specs.get("battery_capacity", "")
        price = specs.get("price_rs", "")

        if battery or price:
            contexts.append(
                f"{product} battery: {battery}, price: {price} INR"
            )

        for review in profile.get("reviews", [])[:2]:
            text = review.get("text", "").strip()

            if not text or text == "{}":
                continue

            if len(text) > 150:
                text = text[:150]

            contexts.append(f"{product}: {text}")

    contexts = [
        c for c in contexts
        if c and len(c.strip()) > 20
    ]

    return contexts[:8] if contexts else ["No valid context available"]


#Orchestrator
def run_rag_for_eval(idea_json):
    constraints = idea_json["constraints"]
    category = detect_category(idea_json)
    query = build_search_query(idea_json)

    a_docs, y_docs, s_docs = retrieve_products(query, category)

    grouped = group_by_product(a_docs, y_docs, s_docs)
    profiles = build_product_profiles(grouped)
    ranked = rank_products(profiles, constraints)

    if not ranked:
        return None

    report, _ = generate_report_for_eval(ranked, idea_json)

    answer = extract_text_answer(report)
    contexts = clean_contexts(ranked)

    if not answer or not contexts:
        return None

    return {
        "question": idea_json["idea_raw"],
        "answer": answer,
        "contexts": contexts
    }


#Build Dataset
def build_eval_dataset(ideas):
    data = {
        "question": [],
        "answer": [],
        "contexts": []
    }

    for idea_json in ideas:
        print(f"\nProcessing idea: {idea_json['idea_raw'][:50]}...")
        result = run_rag_for_eval(idea_json)

        if not result:
            print("⚠️ Skipping invalid sample")
            continue

        if len(result["contexts"]) < 2:
            print("⚠️ Skipping weak context sample")
            continue

        data["question"].append(result["question"])
        data["answer"].append(result["answer"])
        data["contexts"].append(result["contexts"])

    return Dataset.from_dict(data)


#Evaluation
def evaluate_rag(dataset):
    if len(dataset) == 0:
        raise ValueError("No valid samples")

    evaluator_llm = ChatGoogleGenerativeAI(
        model="gemini-2.5-flash",
        google_api_key=key,
        temperature=0
    )

    result = evaluate(
        dataset,
        metrics=[faithfulness, answer_relevancy],
        llm=evaluator_llm,
        embeddings=embeddings,
        run_config={"max_workers": 2}   # 🔥 FIX TIMEOUT
    )

    return result


#Driver Code
def run_full_evaluation(idea_files):
    ideas = []

    for path in idea_files:
        with open(path, "r", encoding="utf-8") as f:
            ideas.append(json.load(f))

    dataset = build_eval_dataset(ideas)

    print("\nSample input to RAGAS:")
    print(dataset[0])

    results = evaluate_rag(dataset)

    df = results.to_pandas().fillna(0)

    print("\n=== Evaluation Results ===")
    print(df)

    print("\n=== Averages ===")
    print(df.mean())

    df.to_csv("rag_evaluation_results_fixed2.csv", index=False)

    return df


if __name__ == "__main__":
    idea_files = [
        f"./Ideas/idea{i}.json" for i in range(1, 5)
    ]

    run_full_evaluation(idea_files)