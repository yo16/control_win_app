# 操作対象のウィンドウを調べる
import pywinauto
import pyautogui
import re
from typing import Pattern, Any


from .yomitoku_text.yomitoku_window_text import yomitoku_window_text


# OCR処理を実行するかどうかのフラグ
# 本番時はTrue
DO_OCR_TEXT = True


def research_window_controls(window_title: str):
    app = pywinauto.Application(backend="uia").connect(title_re=window_title)

    main = app.window(title_re=window_title)
    # 最小化されていたら復元
    if main.is_minimized:
        main.restore()
    # アクティブ化
    main.set_focus()


    # mainの位置情報(left, top, right, bottom)を取得
    #left = main.rectangle().left
    #top = main.rectangle().top
    #right = main.rectangle().right
    #bottom = main.rectangle().bottom

    # mainのTitleBarのメニューから、"メディア事業部"をクリック
    # OCRが、「テ＋濁点」の「デ」を書くので、「デ」と「テ＋濁点」の両方を検索
    click_title_bar_menu(main, r"メ(デ|テ\u3099)ィア事業部")

    # main直下のLcSplitterを取得
    splitter = None
    for child in main.children():
        if child.class_name() == "LcSplitter":
            splitter = child
            break

    # mainのLcSplitterの２つの子要素のLcWidgetを取得
    controls = []
    for child in splitter.children():
        if child.class_name() == "LcWidget":
            controls.append(child)
    # 2つであることを確認
    assert len(controls) == 2, "LcWidgetが2つではありません"

    # 2つのLcWidgetのうち、leftの小さい方が左ペインで、大きい方が右ペイン
    widget1_left = controls[0].rectangle().left
    widget2_left = controls[1].rectangle().left
    if widget1_left < widget2_left:
        left_widget = controls[0]
        right_widget = controls[1]
    else:
        left_widget = controls[1]
        right_widget = controls[0]
    
    # 左ペインの中から、"高津区の情報広場"をクリック
    click_talkroom_name(left_widget, "高津区の情報広場")

    # 右ペインの中から、高津区の情報広場の人数を取得
    member_count = get_talkroom_member_count(right_widget)
    print(f"高津区の情報広場の人数: {member_count}")

    return member_count



# TitleBarの、指定されたメニューをクリックする
def click_title_bar_menu(main_control: Any, menu_name_pattern: Pattern[str]):
    # mainの子コントロールのリストの中から、"class_name=LcTitleBar"を探す
    title_bar = None
    for control in main_control.children():
        className = control.class_name()
        if className == "LcTitleBar":
            title_bar = control
            break
    
    # title_barの子コントロールリストの中から、"class_name=TabBar"を探す
    tab_bar = None
    for control in title_bar.children():
        className = control.class_name()
        if className == "TabBar":
            tab_bar = control
            break
    # tab_barの位置
    tab_bar_left = tab_bar.rectangle().left
    tab_bar_top = tab_bar.rectangle().top
    tab_bar_right = tab_bar.rectangle().right
    tab_bar_bottom = tab_bar.rectangle().bottom
    
    # tab_barの位置を取得して、yomitoku_window_textを呼び出し、テキストを取得
    parsed_texts = yomitoku_window_text(tab_bar_left, tab_bar_top, tab_bar_right, tab_bar_bottom, DO_OCR_TEXT)
    #print(parsed_texts)

    # parsed_textsの中の、contentsが、"メディア事業部"のboxを取得
    media_business_department_box = None
    for parsed_text in parsed_texts:
        m = re.search(menu_name_pattern, parsed_text["contents"])
        if m:
            media_business_department_box = parsed_text["box"]
            break
        
    #print(media_business_department_box)
    
    # 位置が画像の位置になっているので、絶対位置に変換
    media_business_department_box[0] += tab_bar_left
    media_business_department_box[1] += tab_bar_top
    media_business_department_box[2] += tab_bar_left
    media_business_department_box[3] += tab_bar_top
    #print(media_business_department_box)

    # その位置(+5px, +5px)をクリック
    #print(f"clicking: {media_business_department_box[0] + 5}, {media_business_department_box[1] + 5}")
    pyautogui.click(media_business_department_box[0] + 5, media_business_department_box[1] + 5)

    return



# 左ペインの中から、指定されたテキストをクリックする
def click_talkroom_name(left_widget: Any, talkroom_name_pattern: Pattern[str]):
    # left_widgetの位置情報を取得
    left_widget_left = left_widget.rectangle().left
    left_widget_top = left_widget.rectangle().top
    left_widget_right = left_widget.rectangle().right
    left_widget_bottom = left_widget.rectangle().bottom
    print(f"left_widget_pos: {left_widget_left}, {left_widget_top}, {left_widget_right}, {left_widget_bottom}")

    # left_widgetの中の、LcListViewクラスをすべて取得
    list_views = find_controls(left_widget, "LcListView")
    for list_view in list_views:
        list_view_left = list_view.rectangle().left
        list_view_top = list_view.rectangle().top
        list_view_right = list_view.rectangle().right
        list_view_bottom = list_view.rectangle().bottom
        print(f"list_view_pos: {list_view_left}, {list_view_top}, {list_view_right}, {list_view_bottom}")

    # 1つであることを確認
    assert len(list_views) == 1, f"LcListViewが1つではありません({len(list_views)})"
    list_view = list_views[0]
    # list_viewの位置情報を取得
    list_view_left = list_view.rectangle().left
    list_view_top = list_view.rectangle().top
    list_view_right = list_view.rectangle().right
    list_view_bottom = list_view.rectangle().bottom

    # left_widgetの位置情報を取得して、yomitoku_window_textを呼び出し、テキストを取得
    parsed_texts = yomitoku_window_text(list_view_left, list_view_top, list_view_right, list_view_bottom, DO_OCR_TEXT)
    #print(parsed_texts)

    # parsed_textsの中の、contentsが、talkroom_nameのboxを取得
    talkroom_name_box = None
    for parsed_text in parsed_texts:
        #print(f"checking:... [{parsed_text['contents']}]")
        if re.search(talkroom_name_pattern, parsed_text["contents"]):
            talkroom_name_box = parsed_text["box"]
            break
    
    # 位置が画像の位置になっているので、絶対位置に変換
    talkroom_name_box[0] += list_view_left
    talkroom_name_box[1] += list_view_top
    talkroom_name_box[2] += list_view_left
    talkroom_name_box[3] += list_view_top
    #print(talkroom_name_box)
    
    # その位置(+5px, +5px)をクリック
    #print(f"clicking: {media_business_department_box[0] + 5}, {media_business_department_box[1] + 5}")
    pyautogui.click(talkroom_name_box[0] + 5, talkroom_name_box[1] + 5)

    return



# 右ペインの中から、上部のテキストから人数を取得
def get_talkroom_member_count(right_widget: Any):
    ## right_widgetの位置情報を取得
    right_widget_left = right_widget.rectangle().left
    #right_widget_top = right_widget.rectangle().top
    #right_widget_right = right_widget.rectangle().right
    right_widget_bottom = right_widget.rectangle().bottom
    print(f"right_widget_left: {right_widget_left}, right_widget_bottom: {right_widget_bottom}")

    # right_widgetの中の、LcWidgetクラスをすべて取得
    widgets = find_controls(right_widget, "LcWidget")

    # leftがright_widget_leftであり、かつ、bottomがright_widget_bottom/2以下であるものを取得
    target_widget = None
    for widget in widgets:
        widget_left = widget.rectangle().left
        widget_bottom = widget.rectangle().bottom
        print(f"widget_left: {widget_left}, widget_bottom: {widget_bottom}")
        if abs(widget_left - right_widget_left) < 10 and widget_bottom <= right_widget_bottom/2:
            target_widget = widget
            break
    assert target_widget is not None, "target_widgetが見つかりません"

    # target_widgetの位置情報を取得
    target_widget_left = target_widget.rectangle().left
    target_widget_top = target_widget.rectangle().top
    target_widget_right = target_widget.rectangle().right
    target_widget_bottom = target_widget.rectangle().bottom

    # left_widgetの位置情報を取得して、yomitoku_window_textを呼び出し、テキストを取得
    parsed_texts = yomitoku_window_text(target_widget_left, target_widget_top, target_widget_right, target_widget_bottom, DO_OCR_TEXT)
    #print(parsed_texts)

    # parsed_textsの中の、contentsに、カッコ書きで人数が記載されている情報を取得する
    member_count = -1
    for parsed_text in parsed_texts:
        #print(f"checking:... [{parsed_text['contents']}]")
        search_result = re.search(r"\((\d+)\)", parsed_text["contents"])
        if search_result:
            # カッコ内の数値を、member_countに代入
            member_count = int(search_result.group(1))
            break
    assert member_count != -1, "member_countが見つかりません"
    
    return member_count



# 指定されたコントロール以下を再帰的に探し、指定されたclass_nameを持つコントロールをすべて返す
def find_controls(control: any, class_name: str, floor: int = 0) -> any:
    controls = []

    # 直下の子コントロールを探す
    for child in control.children():
        if child.class_name() == class_name:
            controls.append(child)
    
    # 再帰的に、直下の子コントロールの中から、指定されたclass_nameを持つコントロールを探す
    for child in control.children():
        controls.extend(find_controls(child, class_name, floor + 1))

    return controls


if __name__ == "__main__":
    #print("Hello, World!")
    research_window_controls("LINE")

