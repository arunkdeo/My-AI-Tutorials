from langchain_core.runnables import RunnableBranch, RunnableLambda
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import PydanticOutputParser, StrOutputParser
from langchain_google_genai.chat_models import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field
from typing import Literal
from dotenv import load_dotenv

load_dotenv()

class Feedback(BaseModel):
    sentiment: Literal['Positive', 'Negative'] = Field(description='Give the sentiment of the feedback')

model = ChatGoogleGenerativeAI(
    model='gemini-3.6-flash',
)

sentiment_parser = PydanticOutputParser(pydantic_object=Feedback)
text_parser = StrOutputParser()

sentiment_template = PromptTemplate(
    template="Classify the feedback sentiment as Positive or Negative for the feedback:{feedback} \n {format_instructions}",
    input_variables=['feedback'],
    partial_variables={'format_instructions':sentiment_parser.get_format_instructions()}
)

positive_template = PromptTemplate(
    template='Reply with an an appropriate message for the given positive feedback : {feedback}',
    input_variables=['feedback']
)

negative_template = PromptTemplate(
    template='Reply with an appropriate message for the given negatice feedback : {feedback}',
    input_variables=['feedback']
)

classifier_chain = sentiment_template | model | sentiment_parser

conditional_chain = RunnableBranch(
    (lambda x: x.sentiment == 'Positive' , positive_template | model | text_parser),
    (lambda x: x.sentiment == 'Negative' , negative_template | model | text_parser),
    RunnableLambda(lambda x: 'Could not find any appropriate sentiment for the feedback')
)

final_chain = classifier_chain | conditional_chain

response = final_chain.invoke({"feedback":"This is a wonderful phone."})
print(f'Response: {response}')