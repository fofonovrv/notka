from aiogram_dialog import Window

# from aiogram_dialog.widgets.kbd import Start, Row
# from aiogram_dialog.widgets.text import Const
from aiogram_dialog.widgets.media import StaticMedia

# from ..feedback.states import FeedbackDialog
from aiogram.types import ContentType
from .states import MainMenu

# MENU_IMAGE_URL = "https://i.snipboard.io/O1UHyc.jpg"
MENU_IMAGE_URL = "https://snipboard.io/l8NFVc.jpg"

main_menu_window = Window(
    StaticMedia(
        url=MENU_IMAGE_URL,
        type=ContentType.PHOTO,
    ),
    # Const("Выбери нейросеть для общения"),
    # Row(
    #    Start(Const("Gemini"), id="llm_dialog", state=LLMDialog.start),
    # ),
    # Row(
    #     Start(Const("✍️ Обратная связь"), id="feedback", state=FeedbackDialog.awaiting_message),
    # ),
    # Row(
    #    Start(Const("Подписка на безлимит"), id="sub", state="subscription_dialog:main"),
    # ),
    state=MainMenu.main,
)
