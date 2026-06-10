"""Run the 5 evaluation questions and print results for the README."""

from query import ask
from retriever import embed_and_store, retrieve

EVAL_QUESTIONS = [
    {
        "question": "Which dining hall has better food, Lenoir or Chase?",
        "expected": "Students consistently say Chase has better food options and quality, including a made-to-order pasta bar. Lenoir wins on central North Campus location and BOLO access for non-meal-plan students.",
    },
    {
        "question": "How many PLUS Swipes do you get on the All Access meal plan?",
        "expected": "35 PLUS Swipes on the All Access plan.",
    },
    {
        "question": "What's the best vegan food option on campus?",
        "expected": "Mediterranean Deli (spicy falafel, veggie platters) at BOLO before 3 PM, or Cosmic Cantina vegan platter on Franklin Street for late night. CholaNad also has vegan curries.",
    },
    {
        "question": "What PLUS Swipe options are available after 3 PM?",
        "expected": "Only Chick-fil-A (until 8 PM), Alpaca Peruvian Chicken (until 8 PM), and The Scoop ice cream/sorbet (until 5 PM). No vegan or gluten-free PLUS Swipe combos in the evening.",
    },
    {
        "question": "What are the wait times at the Chase grill station during lunch?",
        "expected": "Documents do NOT contain specific Chase grill wait times — system should refuse or say insufficient information. General lunch rush patterns mentioned for BOLO (12-1 PM) but not Chase grill specifically.",
    },
]


def main():
    embed_and_store()

    print("=" * 70)
    print("EVALUATION RUN — UNC Chapel Hill Dining")
    print("=" * 70)

    for i, item in enumerate(EVAL_QUESTIONS, 1):
        print(f"\n--- Question {i} ---")
        print(f"Q: {item['question']}")
        print(f"Expected: {item['expected']}")

        chunks = retrieve(item["question"])
        print(f"\nRetrieved {len(chunks)} chunks:")
        for c in chunks:
            print(f"  [{c['source']}] dist={c['distance']:.3f} | {c['text'][:100]}...")

        result = ask(item["question"])
        print(f"\nAnswer: {result['answer']}")
        print(f"Sources: {result['sources']}")
        print("-" * 70)


if __name__ == "__main__":
    main()
