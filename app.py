# 영업팀 매출 현황 대시보드 (화면 뼈대)
# 실행: 터미널에서  streamlit run app.py

import streamlit as st  # 웹 화면을 만드는 라이브러리
import pandas as pd  # 표(엑셀 같은 데이터)를 다루는 라이브러리

# 페이지 기본 설정 (스크립트 맨 위에 한 번 쓴다)
st.set_page_config(
    page_title="매출 현황 대시보드",  # 브라우저 탭에 보이는 이름
    layout="wide",  # 화면 가로를 넓게 쓴다
)

# 제목과 캡션 (데이터에 문제가 있어도 제목은 보이도록 데이터 읽기보다 먼저 둔다)
st.title("영업팀 매출 현황")  # 페이지 맨 위 큰 제목
st.caption("데이터 기준: 2026년 1~10월 · 출처: 수업 제공 sales_sample.csv")  # 제목 아래 작은 회색 안내 글씨 (기간·출처)

# 데이터 설정
DATA_FILE = "sales_sample.csv"  # 데이터 파일 이름 (app.py와 같은 폴더에서 실행하면 찾을 수 있다)
REQUIRED_COLUMNS = ["date", "region", "category", "sales", "quantity"]  # 꼭 있어야 하는 열


@st.cache_data  # 처음 읽은 결과를 저장해 두고 재사용한다 (조건을 바꿀 때마다 파일을 다시 읽지 않는다)
def load_data(file_name):
    return pd.read_csv(file_name)  # CSV 파일을 표로 읽어 돌려준다


# 확인 1: 파일 읽기 - 파일이 없거나 읽을 수 없으면 안내하고 멈춘다
try:
    df = load_data(DATA_FILE)  # 데이터를 df라는 이름으로 받는다
except FileNotFoundError:  # 파일을 찾지 못했을 때
    st.error(f"데이터 파일({DATA_FILE})을 찾을 수 없습니다. 파일 이름이 맞는지, app.py와 같은 폴더에 있는지 확인한 뒤 그 폴더에서 다시 실행하세요.")
    st.stop()  # 아래 코드는 실행하지 않고 여기서 멈춘다
except Exception:  # 그 밖의 이유로 읽지 못했을 때 (빈 파일, 저장 형식 문제 등)
    st.error(f"데이터 파일({DATA_FILE})을 읽지 못했습니다. 파일이 비어 있지 않은지, 'CSV UTF-8' 형식으로 저장했는지 확인하세요.")
    st.stop()

# 확인 2: 필요한 열 - 없는 열이 있으면 열 이름을 알려 주고 멈춘다
missing_columns = [col for col in REQUIRED_COLUMNS if col not in df.columns]  # 데이터에 없는 열만 모은다
if missing_columns:  # 없는 열이 하나라도 있으면
    st.error(f"데이터에 꼭 필요한 열이 없습니다: {', '.join(missing_columns)}. CSV 첫 줄(열 제목)에 이 이름의 열이 있도록 고친 뒤 새로고침하세요.")
    st.stop()

# 확인 3: 날짜·매출 값 - 계산할 수 있는 형태로 바꾸고, 바꿀 수 없는 값이 있으면 알려 주고 멈춘다
try:
    df["date"] = pd.to_datetime(df["date"])  # date 열을 날짜로 바꾼다
    df["sales"] = pd.to_numeric(df["sales"])  # sales 열을 숫자로 바꾼다
except (ValueError, TypeError):  # 날짜나 숫자로 읽을 수 없는 값이 있을 때
    st.error("date 열이나 sales 열에 읽을 수 없는 값이 있습니다. CSV에서 date는 2026-01-01처럼, sales는 55400처럼 적혀 있는지 확인하세요.")
    st.stop()
if df["date"].isna().all():  # 데이터가 한 줄도 없거나 날짜가 모두 비어 있으면
    st.error("데이터 파일에 날짜가 적힌 줄이 없습니다. CSV에 데이터가 들어 있는지 확인하세요.")
    st.stop()

# 왼쪽 사이드바: 조건 선택
st.sidebar.header("조건 선택")  # 사이드바 맨 위 제목

# 1) 지역: 여러 개 선택 (기본은 전체 선택)
region_list = sorted(df["region"].dropna().unique())  # 데이터에 있는 지역 목록 (빈칸은 빼고 가나다순)
selected_regions = st.sidebar.multiselect(  # 고른 지역들이 목록으로 들어온다
    "지역",
    region_list,  # 고를 수 있는 지역 목록
    default=region_list,  # 처음에는 전체 선택
    placeholder="지역을 고르세요",  # 모두 지웠을 때 칸에 보이는 안내 글 (기본값은 영어 'Choose options')
)

# 2) 카테고리: 드롭다운 ('전체' 포함)
category_list = ["전체"] + sorted(df["category"].dropna().unique())  # 맨 앞에 '전체'를 붙인 카테고리 목록 (빈칸은 뺀다)
selected_category = st.sidebar.selectbox("카테고리", category_list)  # 처음에는 첫 항목('전체')이 골라져 있다

# 3) 기간: 시작일~종료일 슬라이더
first_day = df["date"].min().date()  # 데이터의 첫 날짜
last_day = df["date"].max().date()  # 데이터의 마지막 날짜
start_date, end_date = st.sidebar.slider(  # 고른 시작일과 종료일이 차례로 들어온다
    "기간",
    min_value=first_day,  # 슬라이더 왼쪽 끝
    max_value=last_day,  # 슬라이더 오른쪽 끝
    value=(first_day, last_day),  # 처음에는 전체 기간 (값을 2개 주면 범위를 고르는 슬라이더가 된다)
    format="YYYY-MM-DD",  # 날짜 표시 모양
)

# 조건으로 걸러낸 데이터 = filtered (아래 지표·그래프·표는 모두 filtered를 쓴다)
filtered = df[df["region"].isin(selected_regions)]  # 고른 지역만 남긴다
if selected_category != "전체":  # '전체'가 아니면
    filtered = filtered[filtered["category"] == selected_category]  # 고른 카테고리만 남긴다
filtered = filtered[filtered["date"].dt.date.between(start_date, end_date)]  # 기간 안의 날짜만 남긴다 (양 끝 날짜 포함)

st.sidebar.write(f"선택 조건: {len(filtered):,}건 / 전체 {len(df):,}건")  # 필터 아래 건수 표시

# 확인 4: 조건에 맞는 데이터가 0건이면 안내만 하고 멈춘다
if filtered.empty:
    st.info("선택한 조건에 맞는 데이터가 없습니다. 왼쪽 사이드바에서 지역을 더 고르거나 기간을 늘려 조건을 넓혀 보세요.")  # 파란 안내 상자
    st.stop()  # 아래(탭·지표·그래프·표)는 그리지 않는다

# 본문: 탭 두 개 ('요약', '상세 데이터')
tab_summary, tab_detail = st.tabs(["요약", "상세 데이터"])  # 이름 목록 순서대로 탭이 생긴다

with tab_summary:  # '요약' 탭 안에 보일 내용
    # 요약 지표 계산 (표의 한 줄 = 주문 1건)
    total_sales = filtered["sales"].sum()  # 총매출: sales 열을 모두 더한 값
    order_count = len(filtered)  # 주문 건수: 표의 행(줄) 수
    avg_order = filtered["sales"].mean()  # 평균 주문액: 주문 1건당 평균 매출 (= 총매출 ÷ 주문 건수)

    # 지표 3개를 가로로 나란히 보여 준다
    col1, col2, col3 = st.columns(3)  # 화면을 가로 3칸으로 나눈다
    col1.metric("총매출", f"{total_sales:,.0f}원")  # :,.0f → 천 단위 쉼표, 소수점 없이 + '원'
    col2.metric("주문 건수", f"{order_count:,}건")  # :, → 천 단위 쉼표 + '건'
    col3.metric("평균 주문액", f"{avg_order:,.0f}원")  # 소수점은 반올림해 원 단위로 + '원'

    # 그래프용 데이터 만들기 (데이터가 2026년 한 해뿐이라 월은 숫자 1~10으로 묶는다)
    monthly_sales = filtered.groupby(filtered["date"].dt.month)["sales"].sum()  # date에서 월 숫자만 뽑아 월별 매출 합계
    all_months = range(start_date.month, end_date.month + 1)  # 고른 기간 안의 모든 달
    monthly_sales = monthly_sales.reindex(all_months, fill_value=0).rename_axis("월")  # 주문이 없는 달은 0으로 채우고(선이 건너뛰지 않게), 축 이름은 '월'
    region_sales = filtered.groupby("region")["sales"].sum().sort_values(ascending=False)  # 지역별 매출 합계, 큰 순서대로 정렬

    # 그래프 2개를 가로로 나란히 놓는다
    left, right = st.columns(2)  # 화면을 가로 2칸으로 나눈다

    with left:  # 왼쪽 칸: 월별 매출 추이
        st.subheader("월별 매출 추이")  # 그래프 소제목
        st.line_chart(monthly_sales, x_label="월", y_label="매출(원)")  # 선 그래프 (가로축 월, 세로축 매출)

    with right:  # 오른쪽 칸: 지역별 매출
        st.subheader("지역별 매출")  # 그래프 소제목
        st.bar_chart(  # 막대 그래프
            region_sales,  # 위에서 만든 지역별 매출 합계
            horizontal=True,  # 가로 막대: 지역 이름이 눕지 않고 바로 읽히고, 1위가 맨 위에 온다
            sort=False,  # 다시 정렬하지 말고 위에서 정렬한 순서(큰 순서) 그대로 그린다
            x_label="지역",  # 지역 축 이름 (가로 막대라 화면에서는 세로축에 붙는다)
            y_label="매출(원)",  # 매출 축 이름 (화면에서는 가로축에 붙는다)
        )

with tab_detail:  # '상세 데이터' 탭 안에 보일 내용
    st.dataframe(  # 데이터를 표로 보여 준다
        filtered,  # 조건으로 걸러낸 데이터
        width="stretch",  # 표를 화면 폭에 맞춘다
        hide_index=True,  # 맨 왼쪽 행 번호(0, 1, 2 ...)를 숨긴다
        column_config={  # 화면에 보이는 모양만 바꾼다 (데이터 안의 값과 열 이름은 그대로)
            "date": st.column_config.DateColumn("날짜", format="YYYY-MM-DD"),  # 시간 없이 날짜만 (예: 2026-01-01)
            "region": "지역",  # 글자만 주면 열 제목만 바뀐다
            "category": "카테고리",  # 열 제목만 바꾼다
            "sales": st.column_config.NumberColumn("매출", format="%,d원"),  # 쉼표 + '원' (예: 55,400원)
            "quantity": "수량",  # 열 제목만 바꾼다
        },
    )

# 화면 맨 아래: 경영 판단 (조건 선택과 상관없이 전체 데이터로 계산해 적은 고정 문장)
st.subheader("이 화면으로 내릴 수 있는 경영 판단")  # 소제목
st.caption("전체 데이터 기준 (2026년 1~10월 150건, 왼쪽 조건 선택과 상관없음)")  # 어떤 데이터 기준인지 밝힌다
st.markdown(  # 두 문장을 목록으로 보여 준다
    "- 전자제품이 전체 매출의 약 68%를 차지하므로 전자제품 재고와 판촉을 가장 먼저 챙긴다.\n"
    "- 광주는 주문 건수(33건)가 두 번째로 많지만 매출(약 594만 원)은 가장 적어, 주문당 금액을 높일 묶음 판매·고가 품목 판촉을 검토한다."
)
