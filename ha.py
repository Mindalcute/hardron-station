import streamlit as st
import time
import random
import datetime
import pandas as pd
import plotly.express as px

# PWA 설정
st.markdown("""
<link rel="manifest" href="./manifest.json">
<meta name="theme-color" content="#ff6b6b">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="default">
<meta name="apple-mobile-web-app-title" content="하드론">
<link rel="apple-touch-icon" href="data:image/svg+xml;base64,PHN2ZyB3aWR0aD0iMTkyIiBoZWlnaHQ9IjE5MiIgdmlld0JveD0iMCAwIDE5MiAxOTIiIGZpbGw9Im5vbmUiIHhtbG5zPSJodHRwOi8vd3d3LnczLm9yZy8yMDAwL3N2ZyI+CjxyZWN0IHdpZHRoPSIxOTIiIGhlaWdodD0iMTkyIiBmaWxsPSIjRkY2QjZCIi8+Cjx0ZXh0IHg9Ijk2IiB5PSIxMTAiIGZvbnQtZmFtaWx5PSJBcmlhbCIgZm9udC1zaXplPSI4MCIgZmlsbD0id2hpdGUiIHRleHQtYW5jaG9yPSJtaWRkbGUiPvCfmoE8L3RleHQ+Cjwvc3ZnPg==">
""", unsafe_allow_html=True)

# 기존 페이지 설정
st.set_page_config(
    page_title="하드론 드론 스테이션",
    page_icon="🚁",
    layout="wide"
)
# 사이드바 설정
st.sidebar.title("🛠️ 시스템 설정")
auto_refresh = st.sidebar.checkbox("자동 새로고침 (5초)", value=True)
show_details = st.sidebar.checkbox("상세 정보 표시", value=True)
alert_threshold = st.sidebar.slider("알림 임계값 (택배 개수)", 0, 32, 24)

# 메인 타이틀
st.title("🚁 하드론 : 드론 택배 스테이션 실시간 모니터링")
st.markdown("**농촌형 소규모 드론 물류 스테이션 - 창의설계 경진대회**")
st.markdown("---")

# 스마트 분류 로직 (ToF 센서 기반)
def smart_conveyor_loading(max_per_conveyor=8):
    """
    ToF 센서 기반 스마트 분류 로직:
    1. 가장 적은 물량이 있는 컨베이어 우선 배치
    2. 동일한 물량일 경우 1→2→3→4 순서 우선
    3. 드론이 실시간으로 가져가서 컨베이어가 동적으로 변함
    """
    import random
    
    # 총 택배 수량 (드론이 계속 가져가므로 동적)
    total_packages = random.randint(0, max_per_conveyor * 3)  # 최대 24개 (실시간 처리)
    conveyor_loads = [0, 0, 0, 0]
    
    # 각 택배를 하나씩 배치 (실제 ToF 센서 로직)
    for package_num in range(total_packages):
        # 현재 가장 적은 물량 찾기
        min_load = min(conveyor_loads)
        
        # 가장 적은 물량을 가진 컨베이어들 후보
        candidates = [i for i, load in enumerate(conveyor_loads) if load == min_load]
        
        # 후보 중 가장 작은 번호 선택 (1→2→3→4 순서)
        target_conveyor = min(candidates)
        
        # 최대 8개까지만 적재 가능
        if conveyor_loads[target_conveyor] < max_per_conveyor:
            conveyor_loads[target_conveyor] += 1
    
    return conveyor_loads

# 엘리베이터 개별 택배 무게 검사
def get_elevator_packages():
    """엘리베이터에 있는 각 택배의 개별 무게 (각각 10kg 이하여야 함)"""
    import random
    
    # 엘리베이터에 1-3개 택배 존재
    num_packages = random.randint(0, 3)
    packages = []
    
    for i in range(num_packages):
        # 각 택배는 2~15kg 사이 (10kg 초과하면 반려)
        weight = round(random.uniform(2, 15), 1)
        status = "적재 가능" if weight <= 10 else "중량 초과"
        led = "🟢" if status == "적재 가능" else "🔴"
        
        packages.append({
            "택배번호": f"PKG-{i+1:03d}",
            "무게": weight,
            "상태": status,
            "LED": led
        })
    
    return packages

# 실시간 데이터 시뮬레이션
@st.cache_data(ttl=5)
def get_station_status():
    # 스마트 분류된 컨베이어 상태 (ToF 센서 기반)
    conveyor_loads = smart_conveyor_loading()
    
    # 엘리베이터 개별 택배들
    elevator_packages = get_elevator_packages()
    
    # 로봇팔 상태
    robot_arm_status = random.choice(["대기중", "ToF 스캔중", "분류 작업중"])
    
    # 드론 상태 (실시간 처리 중)
    drone_battery = [random.randint(20, 100) for _ in range(4)]
    drone_status = [random.choice(["배송중", "충전중", "대기중"]) for _ in range(4)]
    
    return {
        # 스마트 분류된 컨베이어 (가장 적은 물량 우선 + 1→2→3→4 순서)
        "컨베이어 1": conveyor_loads[0],
        "컨베이어 2": conveyor_loads[1],
        "컨베이어 3": conveyor_loads[2],
        "컨베이어 4": conveyor_loads[3],
        
        # 엘리베이터 개별 택배들
        "엘리베이터 택배들": elevator_packages,
        
        # 로봇팔 시스템
        "로봇팔 상태": robot_arm_status,
        
        # 드론 시스템 (실시간 처리)
        "드론 1 배터리": drone_battery[0],
        "드론 2 배터리": drone_battery[1],
        "드론 3 배터리": drone_battery[2],
        "드론 4 배터리": drone_battery[3],
        "드론 1 상태": drone_status[0],
        "드론 2 상태": drone_status[1],
        "드론 3 상태": drone_status[2],
        "드론 4 상태": drone_status[3],
        
        # 통계 정보
        "총 처리량": random.randint(50, 200),
        "시간당 처리량": random.randint(10, 16),
        "마지막 업데이트": datetime.datetime.now().strftime("%H:%M:%S"),
        
        # 환경 정보
        "온도": random.randint(20, 35),
        "습도": random.randint(40, 80),
        "풍속": random.uniform(0, 10)
    }

# 데이터 로드
status = get_station_status()

# 알림 시스템
total_packages = sum([status[f"컨베이어 {i}"] for i in range(1, 5)])
if total_packages >= alert_threshold:
    st.error(f"⚠️ 알림: 총 대기 택배가 {total_packages}개입니다! (임계값: {alert_threshold}개)")

# 엘리베이터 중량 초과 택배 확인
elevator_packages = status["엘리베이터 택배들"]
overweight_packages = [pkg for pkg in elevator_packages if pkg["상태"] == "중량 초과"]
if overweight_packages:
    st.error(f"🚫 엘리베이터 중량 초과 택배 {len(overweight_packages)}개 발견! 적색 LED 점등 - 반려 처리됩니다.")

# 시스템 상태 요약
col_status1, col_status2, col_status3, col_status4 = st.columns(4)
with col_status1:
    st.info(f"📦 총 저장용량: 32개 (컨베이어 4개 × 8개)")
with col_status2:
    st.success(f"🚁 드론 실시간 처리: 16개/시간 (4대 × 4개)")
with col_status3:
    utilization = (total_packages / 32) * 100
    st.metric("📊 현재 저장률", f"{utilization:.1f}%")
with col_status4:
    elevator_status = f"{len(elevator_packages)}개 택배 대기"
    st.metric("🛗 엘리베이터", elevator_status)

st.markdown("---")

# 메인 레이아웃
col1, col2, col3 = st.columns([2.5, 2, 1.5])

with col1:
    st.header("📦 스마트 분류 컨베이어 (ToF 센서 기반)")
    
    # ToF 센서 분류 로직 설명
    conveyor_loads = [status[f"컨베이어 {i}"] for i in range(1, 5)]
    min_load = min(conveyor_loads)
    min_candidates = [i+1 for i, load in enumerate(conveyor_loads) if load == min_load]
    next_target = min(min_candidates)
    
    st.info(f"🤖 ToF 센서 분석: 다음 택배 → 컨베이어 {next_target}번 (현재 {min_load}개, 최소 물량)")
    
    # 컨베이어별 현황
    for i in range(1, 5):
        conveyor_key = f"컨베이어 {i}"
        count = status[conveyor_key]
        
        col_conv, col_prog, col_info = st.columns([1, 2, 1])
        
        with col_conv:
            # 우선순위 표시
            if i == next_target:
                priority_text = "🎯 다음 적재 대상"
                priority_color = "inverse"
            elif count == min_load:
                priority_text = "⚖️ 최소 물량"
                priority_color = "normal"
            else:
                priority_text = f"📦 {count}개 대기"
                priority_color = "normal"
            
            st.metric(
                label=f"{conveyor_key}",
                value=f"{count}개",
                delta=priority_text,
                delta_color=priority_color
            )
        
        with col_prog:
            progress = count / 8
            st.progress(progress)
            
            if i == next_target:
                st.caption(f"🔄 다음 적재 - 사용률: {progress*100:.0f}%")
            elif count == 0:
                st.caption(f"✅ 비어있음 - 드론 처리 완료")
            else:
                st.caption(f"📦 처리 대기 중 - {progress*100:.0f}% ({count}/8)")
        
        with col_info:
            if count >= 6:
                st.warning("⚠️ 거의 가득")
            elif count == 0:
                st.success("✅ 처리완료")
            elif i == next_target:
                st.info("🎯 적재예정")
            else:
                st.info(f"📦 {count}개")
    
    # 총 현황
    st.metric("📊 현재 대기 택배", f"{total_packages}개", 
              delta=f"드론이 실시간 처리 중")

with col2:
    st.header("🛗 엘리베이터 개별 택배 검사")
    
    # 엘리베이터 택배별 무게 검사 결과
    if elevator_packages:
        st.subheader(f"📦 현재 {len(elevator_packages)}개 택배 대기 중")
        
        for pkg in elevator_packages:
            col_pkg, col_weight, col_status = st.columns([1, 1, 1])
            
            with col_pkg:
                st.write(f"**{pkg['택배번호']}**")
            
            with col_weight:
                if pkg["상태"] == "중량 초과":
                    st.error(f"{pkg['무게']}kg")
                else:
                    st.success(f"{pkg['무게']}kg")
            
            with col_status:
                st.write(f"{pkg['LED']} {pkg['상태']}")
        
        # 엘리베이터 상태 요약
        approved_count = len([pkg for pkg in elevator_packages if pkg["상태"] == "적재 가능"])
        rejected_count = len([pkg for pkg in elevator_packages if pkg["상태"] == "중량 초과"])
        
        col_approved, col_rejected = st.columns(2)
        with col_approved:
            st.metric("✅ 적재 가능", f"{approved_count}개")
        with col_rejected:
            st.metric("🔴 중량 초과", f"{rejected_count}개")
        
        if rejected_count > 0:
            st.warning(f"⚠️ {rejected_count}개 택배가 10kg 초과로 적색 LED 점등, 반려 처리됩니다.")
    else:
        st.info("🛗 엘리베이터 비어있음 - 사원증 태그 대기 중")
    
    st.markdown("---")
    
    # 로봇팔 상태
    st.subheader("🦾 로봇팔 & ToF 센서")
    robot_status = status["로봇팔 상태"]
    if robot_status == "ToF 스캔중":
        st.warning(f"📡 {robot_status} - 각 컨베이어 물량 측정 중")
    elif robot_status == "분류 작업중":
        st.success(f"🤖 {robot_status} - 컨베이어 {next_target}번으로 이동 중")
    else:
        st.info(f"⏸️ {robot_status} - 다음 택배 대기")

with col3:
    st.header("🚁 드론 현황")
    
    # 드론별 간단 상태
    for i in range(1, 5):
        battery = status[f"드론 {i} 배터리"]
        drone_status = status[f"드론 {i} 상태"]
        
        col_drone, col_batt = st.columns([2, 1])
        with col_drone:
            status_icon = {"배송중": "✈️", "충전중": "🔌", "대기중": "⏸️"}
            st.write(f"{status_icon[drone_status]} 드론 {i}")
        with col_batt:
            if battery < 30:
                st.error(f"{battery}%")
            elif battery < 50:
                st.warning(f"{battery}%")
            else:
                st.success(f"{battery}%")
    
    # 운영 통계
    active_drones = sum([1 for i in range(1, 5) if status[f"드론 {i} 배터리"] > 30])
    delivery_drones = sum([1 for i in range(1, 5) if status[f"드론 {i} 상태"] == "배송중"])
    
    st.metric("✅ 운영 중", f"{active_drones}대")
    st.metric("✈️ 배송 중", f"{delivery_drones}대")
    
    st.markdown("---")
    st.subheader("📊 통계")
    st.metric("📈 총 처리량", f"{status['총 처리량']}개")
    st.metric("⏱️ 시간당 처리", f"{status['시간당 처리량']}개")
    
    st.markdown("---")
    st.subheader("🌤️ 환경")
    st.metric("🌡️ 온도", f"{status['온도']}°C")
    wind_speed = status['풍속']
    if wind_speed > 7:
        st.error(f"💨 {wind_speed:.1f}m/s ⚠️")
    else:
        st.metric("💨 풍속", f"{wind_speed:.1f}m/s")

# 상세 시스템 정보
if show_details:
    st.markdown("---")
    st.header("🔧 엘리베이터 개별 무게 검사 시스템")
    
    st.subheader("⚖️ 로드셀 검사 원리")
    st.success(f"""
    **개별 택배 무게 검사 시스템:**
    1. **사원증 태그** → 엘리베이터 문 개방
    2. **택배 투입** → 로드셀 센서가 **각 택배 개별 무게** 측정
    3. **10kg 이하** → 🟢 녹색 LED, 엘리베이터 상승
    4. **10kg 초과** → 🔴 적색 LED 점등, **반려 처리**
    5. **2층 이송** → 로봇팔이 분류 컨베이어로 이동
    
    ⚠️ **중요:** 전체 무게가 아닌 **각 택배당 10kg 이하**여야 통과!
    """)
    
    # 엘리베이터 택배 상세 테이블
    if elevator_packages:
        st.subheader("📦 엘리베이터 택배 상세 현황")
        elevator_df = pd.DataFrame(elevator_packages)
        st.dataframe(elevator_df, use_container_width=True)

# 실시간 로그
st.markdown("---")
st.header("📋 실시간 시스템 로그")

log_data = []
for i in range(8):
    log_time = datetime.datetime.now() - datetime.timedelta(minutes=i*2)
    events = [
        "사원증 태그 인증 완료, 엘리베이터 개방",
        f"로드셀: 택배 {round(random.uniform(3,12),1)}kg 측정 {'→ 🟢 적재가능' if random.random() > 0.3 else '→ 🔴 중량초과'}",
        f"ToF 센서: 컨베이어 {next_target}번 최소물량({min_load}개) 감지",
        f"로봇팔: 택배를 컨베이어 {next_target}번으로 이동 완료",
        f"드론 {random.randint(1,4)}번: 컨베이어에서 4개 택배 수거",
        "허스키 렌즈: 운송장 GPS 좌표 추출 완료",
        f"드론 {random.randint(1,4)}번: 배송 완료 후 스테이션 복귀",
        "충전 마운트: 자동 거치 및 충전 시작"
    ]
    
    log_data.append({
        "시간": log_time.strftime("%H:%M:%S"),
        "구역": random.choice(["엘리베이터", "로드셀", "ToF센서", "로봇팔", "드론시스템"]),
        "이벤트": random.choice(events),
        "상태": "정상"
    })

df_log = pd.DataFrame(log_data)
st.dataframe(df_log, use_container_width=True, height=200)

# 운영본부 연락처 (새로 추가)
st.markdown("---")
st.subheader("📞 운영본부 연락처")
st.write("""
**🚨 긴급상황 대응팀:**
- 시스템 기술팀: 010-4697-1054
- 드론 운항팀: 010-5580-1541

**📧 일반 문의:**
- 이메일: [deinony2009@naver.com](mailto:deinony2009@naver.com)
- 운영본부: 하드론 시스템 관제센터
""")

# 자동 새로고침
if auto_refresh:
    time.sleep(5)
    st.rerun()

# 하단 정보
st.markdown("---")
st.markdown("**💡 운영 가이드:** 로드셀 센서가 각 택배의 개별 무게(10kg 이하)를 검사합니다. 초과 시 적색 LED 점등 후 반려 처리됩니다.")
st.markdown("**🏆 창의설계 경진대회 - 농촌형 드론 물류 스테이션 '하드론' 팀**")
