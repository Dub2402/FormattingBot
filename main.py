from Source.Formatter import Formatter

from dublib.TelebotUtils import TeleMaster
from dublib.Engine.Configurator import Config
from dublib.Methods.System import Clear
from dublib.Methods.Filesystem import ReadJSON, WriteJSON

from telebot import types

Clear()

Settings = Config("Settings.json")
Settings.load()

MasterBot = TeleMaster(Settings["token"])
Bot = MasterBot.bot

@Bot.message_handler(commands = ["start"])
def ProcessCommandStart(Message: types.Message):

	Bot.send_message(
		chat_id = Message.chat.id,
		text = "Введите текст, который нужно перевести в формат HTML."
	)

@Bot.message_handler(content_types = ["text"])
def ProcessText(Message: types.Message):

	formatting_text = Formatter.telegram_to_html(Message.text, Message.entities)
	len_text = len(formatting_text)

	Bot.send_message(
		chat_id = Message.chat.id,
		text = f"После форматирования ваше сообщение содержит " + "<b>" + str(len_text) + "</b>" + " символов. Преобразованное сообщение находится в виде файла. А следующее сообщение показывает как будет отображаться текст в документе пользователю.",
		parse_mode = "HTML"
		) 
	
	temporary_dict = dict()
	temporary_dict["text"] =  formatting_text
	
	WriteJSON("temporary.json", temporary_dict)

	formatting_text = ReadJSON("temporary.json")["text"]

	with open("format.txt", "w", encoding ="utf-8") as formatting_document:
		formatting_document.write(formatting_text)
	
	with open("format.txt", "r", encoding ="utf-8") as formatting_document:
		Bot.send_document(
		chat_id = Message.chat.id,
		document = formatting_document
		)

	try:
		with open("format.txt", "r", encoding ="utf-8") as formatting_document:
			Bot.send_message(
				chat_id = Message.chat.id,
				text = formatting_text,
				parse_mode = "HTML"
				) 
	except:
		Bot.send_message(
			chat_id = Message.chat.id,
			text = "Количество символов более 4096. Telegram не cможет отправить такое сообщение."
			)

Bot.infinity_polling()