
from research_window_controls import research_window_controls


def main():
    # LINEアプリから、高津区の情報広場の人数を取得
    member_count = research_window_controls("LINE")
    #print(member_count)



if __name__ == "__main__":
    main()