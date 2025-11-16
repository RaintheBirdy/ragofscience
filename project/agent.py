from utils import *
from config import *
from prompt import *
import os
from langchain_core.prompts import (PromptTemplate)
from langchain_core.output_parsers import StrOutputParser
from langchain_chroma import Chroma
from langchain_community.vectorstores.faiss import FAISS
from langchain_classic.output_parsers import ResponseSchema,StructuredOutputParser
from langchain_classic.schema import Document
from langchain_core.runnables import RunnablePassthrough,RunnableLambda
from langchain_community.utilities import TextRequestsWrapper
from langchain_classic.agents import Tool
from langchain_classic.agents import create_react_agent,AgentExecutor
from langchain_core.prompts import  ChatPromptTemplate,MessagesPlaceholder
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_community.chat_message_histories import ChatMessageHistory
from langchain_core.runnables.history import RunnableWithMessageHistory
class Agent:
    def __init__(self):
        self.vdb = Chroma(
            persist_directory=os.path.join(os.path.dirname(__file__), './data/db'),
            embedding_function=get_embeddings_model()
        )

    def generic_func(self,x,query: str) -> str:
        prompt = PromptTemplate.from_template(GENERIC_PROMPT_TPL)
        chain = prompt | get_llm_model() | StrOutputParser()

        return chain.invoke({"query": query})

    def retrival_func(self,x,query: str) -> str:
        try:
            docs_scores = self.vdb.similarity_search_with_relevance_scores(query, k=5)
        except Exception as e:
            return f"检索失败：{e}"
        filtered_contents = [
            doc.page_content for doc, score in docs_scores
            if isinstance(score, (int, float)) and score > 0.1
        ]
        joined_context = "\n\n".join(filtered_contents) if filtered_contents else "没有查到"

        # 2) 模板 + 模型 + 解析（LCEL）
        prompt = PromptTemplate.from_template(RETRIVAL_PROMPT_TPL)
        chain = prompt | get_llm_model() | StrOutputParser()
        return chain.invoke({
            "query": query,
            "query_result": joined_context
        })
    def graph_func(self,x,query):
        # 命名实体识别
        response_schemas = [
            ResponseSchema(type='list', name='celeste', description='天体类实体'),
            ResponseSchema(type='list', name='creature', description='生物类实体'),
            ResponseSchema(type='list', name='earth', description='地球类实体'),
            ResponseSchema(type='list',name='experiment',description='实验类实体'),
            ResponseSchema(type='list', name='organ', description='器官类实体'),
            ResponseSchema(type='list', name='project', description='项目类实体'),
            ResponseSchema(type='list', name='substance', description='物质类实体'),
            ResponseSchema(type='list', name='instruction', description='器材类实体'),
            ResponseSchema(type='list', name='scienceofmatter', description='物理类实体'),
            ResponseSchema(type='list', name='technology', description='科技类实体'),
        ]

        output_parser = StructuredOutputParser(response_schemas=response_schemas)
        format_instructions = structured_output_parser(response_schemas)

        ner_prompt = PromptTemplate(
            template=NER_PROMPT_TPL,
            partial_variables={'format_instructions': format_instructions},
            input_variables=['query']
        )

        ner_chain = ner_prompt | get_llm_model() | StrOutputParser()
        result = ner_chain.invoke({'query': query})

        ner_result = output_parser.parse(result)
        graph_templates = []
        for key, template in GRAPH_TEMPLATE.items():
            slot = template['slots'][0]
            slot_values = ner_result[slot]
            for value in slot_values:
                graph_templates.append({
                    'question': replace_token_in_string(template['question'], [[slot, value]]),
                    'cypher': replace_token_in_string(template['cypher'], [[slot, value]]),
                    'answer': replace_token_in_string(template['answer'], [[slot, value]]),
                })
        if not graph_templates:
            return
        graph_documents = [
            Document(page_content=template['question'], metadata=template)
            for template in graph_templates
        ]
        db = FAISS.from_documents(graph_documents, get_embeddings_model())
        graph_documents_filter = db.similarity_search_with_relevance_scores(query, k=3)
        # 执行cql，拿到结果
        query_result = []
        neo4j_conn = get_neo4j_conn()
        for document in graph_documents_filter:
            question = document[0].page_content
            cypher = document[0].metadata['cypher']
            answer = document[0].metadata['answer']
            try:
                result = neo4j_conn.run(cypher).data()
                if result and any(value for value in result[0].values()):
                    answer_str = replace_token_in_string(answer, list(result[0].items()))
                    query_result.append(f'问题：{question}\n答案：{answer_str}')
            except:
                pass
            # 总结答案（LCEL）
            prompt = PromptTemplate.from_template(GRAPH_PROMPT_TPL)
            graph_chain = prompt | get_llm_model() | StrOutputParser()

            inputs = {
                'query': query,
                'query_result': '\n\n'.join(query_result) if len(query_result) else '没有查到'
            }
            return graph_chain.invoke(inputs)
    def search_func(self, query):
        prompt = PromptTemplate.from_template(SEARCH_PROMPT_TPL)

        # 用 LCEL 搭建 llm_chain（保持变量名不变），并把输出包装成 {"output": "..."}
        llm_chain = prompt | get_llm_model() | StrOutputParser() | RunnableLambda(lambda s: {"output": s})

        # 用 LCEL 搭建 llm_request_chain（保持变量名不变），把抓取到的网页文本放进 query_result
        llm_request_chain = (
                {
                    "query": RunnablePassthrough(),
                    "query_result": RunnableLambda(lambda x: TextRequestsWrapper().get(x["url"])),
                }
                | llm_chain
        )

        inputs = {
            'query': query,
            'url': 'https://www.google.com/search?q=' + query.replace(' ', '+')
        }
        return llm_request_chain.invoke(inputs)['output']


    def query(self, query):
        tools = [
            Tool.from_function(
                name = 'generic_func',
                func = lambda x: self.generic_func(x,query),
                description = '可以解答通用领域的知识，例如打招呼，问你是谁等问题',
            ),
            Tool.from_function(
                name = 'retrival_func',
                func = lambda x: self.retrival_func(x,query),
                description = '用于回答寻医问药网相关问题',
            ),
            Tool(
                name = 'graph_func',
                func = lambda x: self.graph_func(x,query),
                description = '检索小学科学知识图谱，获取其中的知识信息',
            ),
            Tool(
                name = 'search_func',
                func = self.search_func,
                description = '其他工具没有正确答案时，通过搜索引擎，回答通用类问题',
            ),
        ]

        # 仍然保留你已有的 prefix / suffix 变量
        prefix = """请用中文，尽你所能回答以下问题。您可以使用以下工具："""
        suffix = """Begin!
    
        History: {chat_history}
        Question: {input}
        Thought:{agent_scratchpad}"""

        # 1) 用 ChatPromptTemplate + MessagesPlaceholder 构建“零样本 ReAct”风格提示
        agent_prompt = ChatPromptTemplate.from_messages([
            ("system",
             "{prefix}\n{tools}\n可调用工具名（逗号分隔）：{tool_names}\n\n"
             "请严格使用以下 ReAct 格式进行推理与工具调用（中文）：\n"
             "Thought: 你的思考\n"
             "Action: 工具名（只能从 {tool_names} 中选择一个）\n"
             "Action Input: 传给该工具的输入\n"
             "Observation: 工具返回的结果\n"
             "（如需多步，重复以上四行）\n"
             "Final Answer: 给用户的最终中文答案\n\n"
             "{suf}"
             ),
            MessagesPlaceholder("chat_history"),
            ("human", "{input}"),
            ("ai", "{agent_scratchpad}"),  # 用字符串占位承接解析器生成的scratchpad
        ]).partial(prefix=prefix, suf=suffix)

        # 2) 直接用 LCEL 创建 ReAct Agent（不再使用 LLMChain）
        agent = create_react_agent(
            llm=get_llm_model(),
            tools=tools,
            prompt=agent_prompt,
        )

        # 3) 仍然使用 ConversationBufferMemory（与原逻辑一致）
        agent_executor = AgentExecutor(
            agent=agent,
            tools=tools,
            verbose=os.getenv('VERBOSE'),
            handle_parsing_errors=True,  # 你之前加的容错可保留
        )

        # 2) 定义会话历史存储（按 session_id 复用）
        store: dict[str, BaseChatMessageHistory] = {}

        def get_session_history(session_id: str) -> BaseChatMessageHistory:
            if session_id not in store:
                store[session_id] = ChatMessageHistory()  # 内存版，可换成 Redis/DB 实现
            return store[session_id]

        # 3) 用消息历史包装可运行体
        agent_chain = RunnableWithMessageHistory(
            agent_executor,
            get_session_history,
            input_messages_key="input",  # 你的输入键
            history_messages_key="chat_history",  # 对应 MessagesPlaceholder("chat_history")
            output_messages_key="output",  # AgentExecutor 的输出键
        )

        # 4) 调用时带上 session_id（按需设为用户ID/会话ID）
        config = {"configurable": {"session_id": "default"}}
        result = agent_chain.invoke({"input": query}, config=config)
        return result["output"]


if __name__ == "__main__":
    agent = Agent()
    # print(agent.query('水的蒸发实验的结论是什么？'))
    # exit()