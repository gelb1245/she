import telebot
import subprocess
import os
import tempfile

TOKEN = "8660636733:AAG0XVzqiU-HqST-DiYDSX3kahJyi9ixuOc"
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def start(message):
    bot.reply_to(message, "/search ник")

@bot.message_handler(commands=['search'])
def search(message):
    args = message.text.split()
    if len(args) < 2:
        bot.reply_to(message, "напиши /search ник")
        return

    username = args[1]
    bot.reply_to(message, f"🔍 Ищу `{username}`...", parse_mode="Markdown")

    try:
        result = subprocess.run(
            ["python", "-m", "sherlock_project.sherlock", username, "--print-found", "--timeout", "10"],
            capture_output=True,
            text=True,
            timeout=120
        )

        output = result.stdout
        found_lines = [line for line in output.split('\n') if '[+]' in line]

        if found_lines:
            # ✅ Сохраняем результаты во временный .txt файл
            with tempfile.NamedTemporaryFile(
                mode='w',
                suffix='.txt',
                prefix=f'sherlock_{username}_',
                delete=False,
                encoding='utf-8'
            ) as f:
                f.write(f"Результаты поиска для: {username}\n")
                f.write(f"Найдено аккаунтов: {len(found_lines)}\n")
                f.write("=" * 40 + "\n\n")
                f.write("\n".join(found_lines))
                tmp_path = f.name

            # ✅ Отправляем файл пользователю
            with open(tmp_path, 'rb') as f:
                bot.send_document(
                    message.chat.id,
                    f,
                    caption=f"✅ Найдено {len(found_lines)} аккаунтов для `{username}`",
                    parse_mode="Markdown",
                    visible_file_name=f"sherlock_{username}.txt"  # чистое имя файла
                )

            os.remove(tmp_path)  # удаляем временный файл

        else:
            bot.reply_to(message, f"❌ Аккаунты для `{username}` не найдены.", parse_mode="Markdown")

    except subprocess.TimeoutExpired:
        bot.reply_to(message, "⏱ Поиск занял слишком долго, попробуй снова.")
    except Exception as e:
        bot.reply_to(message, f"❌ Ошибка: {e}")

bot.polling()