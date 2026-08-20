# ============================================================
# 🐾 AI 반려동물 사주 + 관상 + 보호자 궁합
# Render 배포용
# ============================================================
#
# Render 환경변수:
#   OPENAI_API_KEY = OpenAI API Key
#
# Start Command:
#   python app.py
# ============================================================



# ============================================================
# IMPORT
# ============================================================

import os
import tempfile
import traceback

import gradio as gr

from PIL import Image


from openai import OpenAI


# ============================================================
# API KEY
# ============================================================

OPENAI_API_KEY = os.environ.get("OPENAI_API_KEY")

if not OPENAI_API_KEY:
    raise RuntimeError(
        "OPENAI_API_KEY가 없습니다.\n"
        "Render 환경변수(Environment Variables)에 OPENAI_API_KEY를 등록하세요."
    )

print("✅ API KEY 확인 완료")


# ============================================================
# OPENAI CLIENT
# ============================================================

client = OpenAI(
    api_key=OPENAI_API_KEY
)

MODEL = "gpt-5.6"


# ============================================================
# 입력값 확인
# ============================================================

def has_value(value):

    if value is None:
        return False

    text = str(value).strip()

    if text == "":
        return False

    if text in ["모름", "미상", "모르겠음"]:
        return False

    return True


# ============================================================
# 분석 모드
# ============================================================

def get_mode(
    pet_birth,
    pet_birth_time,
    owner_birth,
    owner_birth_time
):

    pet_saju = (
        has_value(pet_birth)
        and has_value(pet_birth_time)
    )

    owner_saju = (
        has_value(owner_birth)
        and has_value(owner_birth_time)
    )

    if pet_saju and owner_saju:
        return "FULL"

    if pet_saju:
        return "PET_SAJU"

    return "FACE"


# ============================================================
# 프롬프트
# ============================================================

def create_prompt(
    mode,

    pet_type,
    pet_name,
    pet_gender,
    pet_breed,

    pet_birth,
    pet_birth_time,
    pet_birth_place,

    owner_name,
    owner_gender,
    owner_birth,
    owner_birth_time,
    owner_birth_place
):

    text = f"""
당신은 반려동물 사주와 관상을 해석하는 AI입니다.

전통 명리학과 관상학을 이용한
문화적·오락적 해석으로 작성하세요.

의학적 진단이나 건강상태 판단은 하지 마세요.

사진에서 확인할 수 없는 것은 추측하지 마세요.


==================================================
반려동물
==================================================

종류: {pet_type}
이름: {pet_name}
성별: {pet_gender}
품종: {pet_breed}

생년월일: {pet_birth}
생시: {pet_birth_time}
출생지: {pet_birth_place}


==================================================
보호자
==================================================

이름: {owner_name}
성별: {owner_gender}

생년월일: {owner_birth}
생시: {owner_birth_time}
출생지: {owner_birth_place}


==================================================
분석 모드
==================================================

{mode}


==================================================
관상
==================================================

사진에서 다음을 관찰하세요.

- 얼굴형
- 눈
- 코
- 귀
- 입
- 턱
- 표정
- 얼굴 균형
- 전체적인 인상
- 친화력
- 활동성
- 독립성
- 애착 성향

사진에 보이지 않는 부분은
추측하지 마세요.


==================================================
사주
==================================================

사주 정보가 충분한 경우에만 분석하세요.

가능한 경우:

- 년주
- 월주
- 일주
- 시주
- 천간
- 지지
- 오행
- 오행의 강약
- 성향
- 행동 특성
- 사회성
- 애착 성향

생년월일 또는 생시가 없으면
사주를 임의로 만들어내지 마세요.


==================================================
궁합
==================================================

반려동물과 보호자의 생년월일과 생시가
모두 제공된 경우에만 분석하세요.

다음을 분석하세요.

- 정서적 궁합
- 성격 궁합
- 생활패턴 궁합
- 교감 궁합
- 애착 궁합
- 서로 잘 맞는 부분
- 충돌 가능성
- 함께 생활하는 방법
"""


    if mode == "FACE":

        text += """
==================================================
출력
==================================================

# 🐾 관상 분석

## ⭐ 관상 종합점수

## 👀 얼굴 분석

| 부위 | 분석 |
|---|---|
| 얼굴형 | |
| 눈 | |
| 코 | |
| 귀 | |
| 입 | |
| 표정 | |
| 전체 인상 | |

## ❤️ 관상으로 보는 성향

## ✨ 매력 포인트

## 🔮 종합평

사주 정보가 부족하므로
사주와 궁합은 분석하지 않았다고 표시하세요.
"""


    elif mode == "PET_SAJU":

        text += """
==================================================
출력
==================================================

# 🐾 반려동물 종합 분석

## ⭐ 종합점수

## 🔮 사주 분석

### 사주 구조

### 오행

### 성향

### 행동 특성

## 👀 관상 분석

### 얼굴

### 눈

### 코

### 귀

### 표정

## ❤️ 성격

## 🐾 생활 성향

## 🔮 종합평

보호자 정보가 부족하므로
보호자와의 궁합은 분석하지 않았다고 표시하세요.
"""


    else:

        text += """
==================================================
출력
==================================================

# 🐾 반려동물 종합 분석

## ⭐ 종합점수

## 🔮 반려동물 사주

### 사주 구조

### 오행

### 성향

### 행동 특성

## 👀 반려동물 관상

### 얼굴형

### 눈

### 코

### 귀

### 입

### 표정

### 전체 인상

## ❤️ 반려동물 성격


# 👤 보호자 분석

## 🔮 보호자 사주 성향


# ❤️ 보호자 × 반려동물 궁합

## ⭐ 궁합 점수

| 항목 | 점수 |
|---|---:|
| 정서적 궁합 | |
| 성격 궁합 | |
| 생활 궁합 | |
| 교감 궁합 | |
| 애착 궁합 | |

## 👍 잘 맞는 부분

## ⚠️ 주의할 부분

## 🍀 함께 생활하는 방법

## 🔮 최종 총평
"""

    return text


# ============================================================
# 이미지 저장
# ============================================================

def save_image(image):

    if image is None:
        return None

    if not isinstance(image, Image.Image):
        image = Image.open(image)

    if image.mode != "RGB":
        image = image.convert("RGB")

    image.thumbnail((1600, 1600))

    temp = tempfile.NamedTemporaryFile(
        suffix=".jpg",
        delete=False
    )

    path = temp.name

    temp.close()

    image.save(
        path,
        format="JPEG",
        quality=90
    )

    return path


# ============================================================
# AI 분석
# ============================================================

def analyze_pet(

    pet_type,
    pet_name,
    pet_gender,
    pet_breed,

    pet_birth,
    pet_birth_time,
    pet_birth_place,

    owner_name,
    owner_gender,
    owner_birth,
    owner_birth_time,
    owner_birth_place,

    pet_image
):

    if pet_image is None:
        return "📷 반려동물 사진을 올려주세요."


    uploaded_file = None

    try:

        # ------------------------------------------
        # 분석 모드
        # ------------------------------------------

        mode = get_mode(
            pet_birth,
            pet_birth_time,
            owner_birth,
            owner_birth_time
        )


        if mode == "FULL":
            mode_name = "🔮 사주 + 👀 관상 + ❤️ 궁합"

        elif mode == "PET_SAJU":
            mode_name = "🔮 사주 + 👀 관상"

        else:
            mode_name = "👀 관상"


        # ------------------------------------------
        # 이미지 저장
        # ------------------------------------------

        image_path = save_image(
            pet_image
        )


        # ------------------------------------------
        # OpenAI Files API
        # ------------------------------------------

        with open(
            image_path,
            "rb"
        ) as f:

            uploaded_file = client.files.create(
                file=f,
                purpose="vision"
            )


        # ------------------------------------------
        # Prompt
        # ------------------------------------------

        prompt = create_prompt(

            mode,

            pet_type,
            pet_name,
            pet_gender,
            pet_breed,

            pet_birth,
            pet_birth_time,
            pet_birth_place,

            owner_name,
            owner_gender,
            owner_birth,
            owner_birth_time,
            owner_birth_place

        )


        # ------------------------------------------
        # Responses API
        # ------------------------------------------

        response = client.responses.create(

            model=MODEL,

            input=[

                {
                    "role": "user",

                    "content": [

                        {
                            "type": "input_text",
                            "text": prompt
                        },

                        {
                            "type": "input_image",
                            "file_id": uploaded_file.id
                        }

                    ]
                }

            ]
        )


        result = response.output_text


        return (
            "## 🔎 분석 모드\n\n"
            + mode_name
            + "\n\n---\n\n"
            + result
        )


    except Exception as e:

        print(
            traceback.format_exc()
        )

        return (
            "## ❌ AI 분석 오류\n\n"
            "```text\n"
            + str(e)
            + "\n```"
        )


    finally:

        # 임시파일 삭제
        try:
            if uploaded_file:
                client.files.delete(
                    uploaded_file.id
                )
        except:
            pass


# ============================================================
# CSS
# ============================================================

css = """
#title {
    text-align: center;
    font-size: 32px;
    font-weight: 800;
}

#subtitle {
    text-align: center;
    color: #666;
}

#analyze {
    height: 60px;
    font-size: 20px;
    font-weight: 700;
}

#result {
    min-height: 700px;
}
"""


# ============================================================
# GRADIO
# ============================================================

with gr.Blocks(
    title="AI 반려동물 사주 · 관상 · 궁합",
    theme=gr.themes.Soft(),
    css=css
) as demo:

    gr.Markdown(
        "# 🐾 AI 반려동물 사주 · 관상 · 궁합",
        elem_id="title"
    )

    gr.Markdown(
        "강아지와 고양이의 관상 · 사주 · 보호자 궁합 분석",
        elem_id="subtitle"
    )


    with gr.Row():

        # ==========================================
        # 반려동물
        # ==========================================

        with gr.Column():

            gr.Markdown(
                "## 🐶🐱 반려동물 정보"
            )

            pet_type = gr.Radio(
                ["강아지", "고양이"],
                value="강아지",
                label="종류"
            )

            pet_name = gr.Textbox(
                label="이름",
                placeholder="예: 몽이"
            )

            pet_gender = gr.Radio(
                ["수컷", "암컷"],
                value="수컷",
                label="성별"
            )

            pet_breed = gr.Textbox(
                label="품종",
                placeholder="예: 말티즈"
            )

            pet_birth = gr.Textbox(
                label="생년월일",
                placeholder="예: 2020-05-12"
            )

            pet_birth_time = gr.Textbox(
                label="생시",
                placeholder="예: 07:30"
            )

            pet_birth_place = gr.Textbox(
                label="출생지",
                placeholder="예: 서울"
            )

            pet_image = gr.Image(
                type="pil",
                sources=["upload", "webcam"],
                label="📷 반려동물 사진"
            )


        # ==========================================
        # 보호자
        # ==========================================

        with gr.Column():

            gr.Markdown(
                "## 👤 보호자 정보"
            )

            owner_name = gr.Textbox(
                label="이름",
                placeholder="선택사항"
            )

            owner_gender = gr.Radio(
                ["남성", "여성"],
                value="남성",
                label="성별"
            )

            owner_birth = gr.Textbox(
                label="생년월일",
                placeholder="예: 1981-03-20"
            )

            owner_birth_time = gr.Textbox(
                label="생시",
                placeholder="예: 06:40"
            )

            owner_birth_place = gr.Textbox(
                label="출생지",
                placeholder="예: 거제"
            )

            gr.Markdown(
                """
### 🔮 자동 분석

📷 **사진만**
→ 관상

📅 **반려동물 생년월일 + 생시**
→ 사주 + 관상

👤 **보호자 생년월일 + 생시**
→ 사주 + 관상 + 궁합

모르는 정보는 비워두세요.
"""
            )


    # ==============================================
    # 분석 버튼
    # ==============================================

    analyze_button = gr.Button(
        "🔮 종합 분석하기",
        variant="primary",
        elem_id="analyze"
    )


    # ==============================================
    # 결과
    # ==============================================

    gr.Markdown(
        "## 📜 분석 결과"
    )

    result = gr.Markdown(
        "사진을 올리고 **종합 분석하기**를 눌러주세요.",
        elem_id="result"
    )


    analyze_button.click(
        fn=analyze_pet,

        inputs=[
            pet_type,
            pet_name,
            pet_gender,
            pet_breed,

            pet_birth,
            pet_birth_time,
            pet_birth_place,

            owner_name,
            owner_gender,
            owner_birth,
            owner_birth_time,
            owner_birth_place,

            pet_image
        ],

        outputs=result
    )


# ============================================================
# START
# ============================================================

print("")
print("============================================")
print("🐾 AI 반려동물 사주 · 관상 · 궁합")
print("============================================")
print("Gradio 실행 중...")
print("")

demo.launch(
    server_name="0.0.0.0",
    server_port=int(os.environ.get("PORT", 7860)),
    share=False,
    debug=False
)