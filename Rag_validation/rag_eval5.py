import pandas as pd

data=pd.read_csv(r"./rag_evaluation_results1.csv")
data["answer_relevancy"]=data["answer_relevancy"].fillna(1)
data["faithfulness"]=data["faithfulness"].fillna(1)
answer_relevancy=data["answer_relevancy"].tolist()
average_relevancy=sum(answer_relevancy)/len(answer_relevancy)
average_faithfulness=sum(data["faithfulness"].tolist())/len(data["faithfulness"].tolist())
print("Average Answer Relevancy:", round(average_relevancy,3))
print("Average Faithfulness:", round(average_faithfulness,3))