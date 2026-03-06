import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from datasets import Dataset
from ragas import evaluate

from src.chains import build_rag_chain, create_eval_llms
from src.retrievers import get_retriever
from src.utils import get_logger, setup_logging


EVAL_DATA = [
    {
        "question": "ما هو دواء VOPERAN SYRUP وما هي استخداماته؟",
        "ground_truth": "يحتوي على Metoclopramide ويُستخدم لحالات الغثيان والقيء وبعض اضطرابات المعدة.",
    },
    {
        "question": "ما هي التحذيرات المتعلقة باستخدام Metoclopramide؟",
        "ground_truth": "توجد تحذيرات عصبية ونفسية وأعراض حركية ومخاطر متعلقة بالاستعمال لفترة طويلة.",
    },
    {
        "question": "كم مدة العلاج القصوى الموصى بها لدواء Metoclopramide؟",
        "ground_truth": "عادة لا يُنصح بتجاوز 12 أسبوعًا إلا بتوجيه طبي متخصص.",
    },
]


def _load_ragas_metrics():
    try:
        from ragas.metrics import answer_relevance, context_precision, faithfulness

        return [faithfulness, answer_relevance, context_precision]
    except ImportError as exc:
        raise RuntimeError(
            "Installed ragas version is incompatible with this eval script metric imports. "
            "Use a ragas version that exports answer_relevance/context_precision/faithfulness "
            "from ragas.metrics, or update the script to the new ragas metrics API."
        ) from exc


def main():
    setup_logging()
    logger = get_logger(__name__)
    logger.info("Starting RAG evaluation")

    judge_llm, main_llm = create_eval_llms()
    retriever = get_retriever()
    rag_chain = build_rag_chain(retriever, llm=main_llm)

    questions, answers, contexts, ground_truths = [], [], [], []
    for item in EVAL_DATA:
        q = item["question"]
        gt = item["ground_truth"]
        response = rag_chain.invoke({"input": q, "chat_history": []})
        questions.append(q)
        answers.append(response.get("answer", ""))
        contexts.append([doc.page_content for doc in response.get("context", [])])
        ground_truths.append(gt)

    dataset = Dataset.from_dict(
        {
            "question": questions,
            "answer": answers,
            "contexts": contexts,
            "ground_truth": ground_truths,
        }
    )

    results = evaluate(
        dataset=dataset,
        metrics=_load_ragas_metrics(),
        llm=judge_llm,
    )
    print(results)


if __name__ == "__main__":
    main()
