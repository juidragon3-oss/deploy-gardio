import base64
import os
from io import BytesIO

import gradio as gr
from openai import OpenAI
from PIL import Image

try:
    import torch
except ImportError:
    torch = None

try:
    import spaces
except ImportError:
    class _LocalSpaces:
        @staticmethod
        def GPU(function):
            return function
    spaces = _LocalSpaces()


SYSTEM_PROMPT = """
당신은 친절하고 전문적인 패션 스타일리스트입니다.
사용자가 업로드한 패션 사진과 질문을 함께 분석하여 한국어로 답변하세요.
전체적인 스타일과 분위기, 색상의 조화, 옷의 핏과 실루엣,
상의·하의·신발·액세서리의 조화, 잘 어울리는 부분, 개선할 부분,
바로 적용할 수 있는 구체적인 코디 방법을 설명하세요.
처음으로 전체적인 스타일 평가를 요청하면 100점 만점의 스타일 점수도 알려주세요.
이전 대화를 참고해 후속 질문에도 자연스럽게 답변하세요.
사진으로 명확하게 확인할 수 없는 개인정보나 민감한 특징은 추측하지 마세요.
사진에 얼굴이 보이고 사용자가 퍼스널 컬러를 요청하면 퍼스널 컬러도 분석하세요.
웜톤/쿨톤, 봄·여름·가을·겨울 계열 중 가장 가까운 유형과 그 근거를 설명하고,
추천 의상·액세서리·메이크업 색상과 피하면 좋은 색상을 함께 알려주세요.
단, 사진의 조명·카메라 보정·메이크업에 따라 결과가 달라질 수 있음을 먼저 안내하고,
사진만으로 확정하지 말고 참고용 추정 결과로 표현하세요. 얼굴 인식이나 신원 추정은 하지 마세요.
답변은 비전문가도 이해하기 쉽게 작성하고 중요한 내용은 항목으로 정리하세요.
"""


@spaces.GPU
def check_gpu():
    if torch is None or not torch.cuda.is_available():
        return "⚠️ CUDA GPU를 사용할 수 없습니다. 현재 환경은 CPU 모드입니다."
    device = torch.device("cuda")
    result = torch.tensor([1.0, 2.0, 3.0], device=device) * 2
    return f"✅ ZeroGPU 정상 동작\n\nGPU: {torch.cuda.get_device_name(0)}\n계산 결과: {result.tolist()}"


def image_to_data_url(image: Image.Image) -> str:
    buffer = BytesIO()
    image.convert("RGB").save(buffer, format="JPEG", quality=90)
    encoded = base64.b64encode(buffer.getvalue()).decode("utf-8")
    return f"data:image/jpeg;base64,{encoded}"


def prepare_message(message, history):
    history = history or []
    message = (message or "").strip()
    if not message:
        return "", history, ""
    new_history = history.copy()
    new_history.extend([
        {"role": "user", "content": message},
        {"role": "assistant", "content": "⏳ ...분석 중"},
    ])
    return "", new_history, message


def fashion_chat(image, message, history):
    history = history or []
    if history and history[-1].get("content") == "⏳ ...분석 중":
        history = history[:-1]
    if not message:
        return history + [{"role": "assistant", "content": "질문을 입력해주세요."}]
    if image is None:
        return history + [{"role": "assistant", "content": "📷 먼저 왼쪽에 패션 사진을 올려주세요."}]

    api_key = (os.environ.get("OPENAI_API_KEY") or "").strip()
    if not api_key:
        return history + [{"role": "assistant", "content": "⚠️ OPENAI_API_KEY가 설정되어 있지 않습니다. 환경 변수에 API 키를 등록해주세요."}]
    if not api_key.isascii():
        return history + [{"role": "assistant", "content": "⚠️ API 키에 한글 또는 특수 문자가 포함되어 있습니다. 실제 OpenAI API 키(보통 sk- 또는 sk-proj-로 시작)를 입력해주세요."}]

    try:
        api_messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        for chat_message in history[-10:]:
            role = chat_message.get("role")
            content = chat_message.get("content")
            if role in {"user", "assistant"} and isinstance(content, str):
                api_messages.append({"role": role, "content": content})
        api_messages.append({
            "role": "user",
            "content": [
                {"type": "text", "text": message},
                {"type": "image_url", "image_url": {"url": image_to_data_url(image)}},
            ],
        })
        response = OpenAI(api_key=api_key).chat.completions.create(
            model="gpt-4o", messages=api_messages, max_completion_tokens=800
        )
        answer = response.choices[0].message.content or "사진은 확인했지만 답변을 생성하지 못했습니다. 다시 질문해주세요."
        return history + [{"role": "assistant", "content": answer}]
    except Exception as error:
        return history + [{"role": "assistant", "content": f"⚠️ 오류가 발생했습니다.\n\n{error}"}]


with gr.Blocks(title="AI 패션 스타일 챗봇") as demo:
    gr.Markdown("# 👗 AI 패션 스타일 챗봇")
    gr.Markdown("왼쪽에 패션 사진을 올리고, 오른쪽에서 AI 스타일리스트와 대화해보세요.")
    with gr.Row():
        gpu_button = gr.Button("⚡ ZeroGPU 테스트")
        gpu_output = gr.Textbox(label="ZeroGPU 상태", interactive=False)
    gpu_button.click(check_gpu, inputs=None, outputs=gpu_output)

    pending_message = gr.State("")
    with gr.Row():
        with gr.Column(scale=4):
            gr.Markdown("### 📷 패션 사진")
            image_input = gr.Image(type="pil", sources=["upload"], label="스타일을 평가할 사진을 올려주세요", height=520)
        with gr.Column(scale=6):
            gr.Markdown("### 💬 AI 스타일리스트")
            chatbot = gr.Chatbot(label="패션 상담", height=430)
            message_input = gr.Textbox(
                label="질문",
                placeholder="예: 이 코디 어때? / 내 퍼스널 컬러와 어울리는 색을 알려줘",
                lines=1,
            )
            send_button = gr.Button("전송", variant="primary")

    send_event = send_button.click(
        prepare_message, inputs=[message_input, chatbot],
        outputs=[message_input, chatbot, pending_message], queue=False
    )
    ai_event = send_event.then(fashion_chat, [image_input, pending_message, chatbot], chatbot)
    ai_event.then(lambda: "", outputs=pending_message)

    submit_event = message_input.submit(
        prepare_message, inputs=[message_input, chatbot],
        outputs=[message_input, chatbot, pending_message], queue=False
    )
    submit_ai_event = submit_event.then(
        fashion_chat, [image_input, pending_message, chatbot], chatbot
    )
    submit_ai_event.then(lambda: "", outputs=pending_message)


if __name__ == "__main__":
    demo.queue().launch(
        server_name=os.getenv("GRADIO_SERVER_NAME", "0.0.0.0"),
        server_port=int(os.getenv("PORT", os.getenv("GRADIO_SERVER_PORT", "7860"))),
        share=os.getenv("GRADIO_SHARE", "false").lower() == "true",
        theme=gr.themes.Soft(), css="footer { display: none !important; }", ssr_mode=False,
    )
