from prompt import *
from utils import *
from agent import *

from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser


class Service():
    def __init__(self):
        self.agent = Agent()

    def get_summary_message(self, message, history):
        llm = get_llm_model()
        prompt = PromptTemplate.from_template(SUMMARY_PROMPT_TPL)
        chain = prompt | llm | StrOutputParser()

        chat_history = ''
        for q, a in history[-2:]:
            chat_history += f'问题:{q}, 答案:{a}\n'

        return chain.invoke({'query': message, 'chat_history': chat_history})

    def answer(self, message, history):
        if history:
            message = self.get_summary_message(message, history)
        return self.agent.query(message)

if __name__ == '__main__':
    service = Service()
    # print(service.answer('水的蒸发实验的结论是什么？', []))

