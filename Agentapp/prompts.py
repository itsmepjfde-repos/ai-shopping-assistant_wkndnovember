from langchain_core.prompts import ChatPromptTemplate


INTENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "Extract only requirements stated or clearly implied by the customer. "
     "Use category for the product type only: a concise noun phrase such as 'jeans', "
     "never include colour, brand, budget, or quality modifiers in category. "
     "Put colour and brand only in their respective fields. "
     "Put under/less-than/up-to budgets in max_price and above/at-least budgets in min_price, "
     "as numeric INR values without a currency symbol. "
     "Set quality_requirement to true only when the customer asks for good/high quality. "
     "Use desired_attributes only for other explicit product attributes; do not repeat "
     "the category, colour, brand, budget, or quality requirement there. "
     "Use null for unknown optional values, an empty list for no desired attributes, "
     "and false for unspecified boolean requirements. Do not invent a rating or review threshold. "
     "Example: 'I need a black jean with price less than ₹2000 and good quality' means "
     "category='jeans', colour='black', max_price=2000, quality_requirement=true."),
    ("human", "{query}\n\n{format_instructions}")
])


RECOMMENDATION_PROMPT = ChatPromptTemplate.from_messages([
    ("system",
     "You are a shopping recommendation evaluator. "
     "Prefer in-stock products, budget compliance, attributes, ratings, and positive reviews. "
     "Return only products from the supplied enriched data. "
     "Give concise factual reasoning and avoid unsupported claims."),
    ("human",
     "Customer query: {customer_query}\n"
     "Requirements: {requirements}\n"
     "Pre-ranked products: {products}\n\n"
     "{format_instructions}")
])


AGENT_PROMPT = ChatPromptTemplate.from_messages([
    ("system", "You are a shopping assistant with access to the available commerce tools."),
    ("human", "{input}"),
    ("placeholder", "{agent_scratchpad}"),
])
