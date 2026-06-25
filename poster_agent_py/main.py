import sys

from graph import build_graph


def main():
    user_input = sys.argv[1] if len(sys.argv) > 1 else input("输入海报需求：")

    app = build_graph()

    initial_state = {
        "user_input": user_input,
        "qa_retry_count": 0,
        "logs": [],
    }

    final = app.invoke(initial_state)

    print("\n=== 结果 ===")
    print(f"成功: {final.get('result', {}).get('success')}")
    print(f"海报: {final.get('final_poster_path')}")
    print("日志:")
    for line in final.get("logs", []):
        print(f"  - {line}")


if __name__ == "__main__":
    main()