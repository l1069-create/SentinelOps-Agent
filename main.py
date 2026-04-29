import os
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes
from agents.auditor import code_auditor_node
from agents.devops import ops_manager_node
from langgraph.graph import StateGraph, END

load_dotenv()

# --- Agent Core Logic ---
def run_agent_workflow(task_desc):
    workflow = StateGraph(dict)
    workflow.add_node("audit", code_auditor_node)
    workflow.add_node("ops", ops_manager_node)
    workflow.set_entry_point("audit")
    workflow.add_edge("audit", "ops")
    workflow.add_edge("ops", END)
    
    app = workflow.compile()
    return app.invoke({"task": task_desc, "code_path": "./", "history": []})

# --- Telegram UI Layer ---
async def start_task(update: Update, context: ContextTypes.DEFAULT_TYPE):
    admin_id = os.getenv("ALLOWED_USER_ID")
    if str(update.effective_user.id) != admin_id:
        await update.message.reply_text("❌ Unauthorized.")
        return
        
    await update.message.reply_text("🚀 SentinelOps-Agent Starting...")
    result = run_agent_workflow(update.message.text)
    await update.message.reply_text(f"✅ Task Complete:\n{str(result)[:500]}...")

if __name__ == "__main__":
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if token:
        app = ApplicationBuilder().token(token).build()
        app.add_handler(CommandHandler("run", start_task))
        print("Bot is running...")
        app.run_polling()
    else:
        print("Please set TELEGRAM_BOT_TOKEN in .env")
