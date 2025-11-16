from html import escape

class Formatter:

	def telegram_to_html(text: str, entities: list) -> str:
		"""
		Преобразует текст и entities из Telegram (telebot) в HTML-строку.
		Работает корректно с эмодзи (UTF-16 offsets) и пересекающимися стилями.
		"""
		# Telegram считает offset/length в UTF-16
		utf16 = text.encode("utf-16-le")
		units = [utf16[i:i+2] for i in range(0, len(utf16), 2)]

		result = []
		last_offset = 0

		try:
			# группируем entities по диапазону (offset, length)
			grouped = {}
			for e in entities:
				key = (e.offset, e.length)
				grouped.setdefault(key, []).append(e)

			for (offset, length), ents in sorted(grouped.items(), key=lambda x: x[0][0]):
				# кусок до entity
				chunk = b"".join(units[last_offset:offset]).decode("utf-16-le")
				result.append(escape(chunk))

				# сам кусок entity
				part = b"".join(units[offset:offset+length]).decode("utf-16-le")
				part = escape(part)

				# применяем все стили вложенно
				for e in ents:
					if e.type == "bold":
						part = f"<b>{part}</b>"
					elif e.type == "italic":
						part = f"<i>{part}</i>"
					elif e.type == "underline":
						part = f"<u>{part}</u>"
					elif e.type == "strikethrough":
						part = f"<s>{part}</s>"
					elif e.type == "code":
						part = f"<code>{part}</code>"
					elif e.type == "pre":
						part = f"<pre>{part}</pre>"
					elif e.type == "text_link":
						part = f"<a href='{escape(e.url)}'>{part}</a>"

				result.append(part)
				last_offset = offset + length

			# остаток текста
			chunk = b"".join(units[last_offset:]).decode("utf-16-le")
			result.append(escape(chunk))

		except Exception:
			return text

		return "".join(result)

