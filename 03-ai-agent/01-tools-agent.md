Runnable :-
It gives the freedom to
experiment and switch between models without rebuilding your entire project from scratch.

![alt text](image.png)

Some of the most common ones are:
• • LLM / Chat Model → the core model that generates responses
• • Prompt Template → formats the input before sending it to the model
• • Output Parser → cleans or structures the model’s response
• • Retriever → fetches relevant data (used in RAG systems)
• • Document Loader → loads data from PDFs, files, etc.
• • Text Splitter → breaks large text into smaller chunks
• • Embeddings Model → converts text into vectors
• • Vector Store → stores and searches embeddings


CHains:
They made our code cleaner, reduced repetition, and allowed us to connect multiple components into a single
pipeline.

<!-- • • LLMChain → for simple prompt + model tasks
• • SequentialChain → for multi-step workflows
• • RouterChain → for dynamic decision making
• • RetrievalQA Chain → for RAG-based applications
 -->

Now there’s one really interesting thing about runnables.
All these different components, whether it’s a prompt template, a model, an output parser, or even your own
function, they all expose the same kind of methods.
For example, you’ve already seen one of them:
👉 invoke()
This is used to run the component on a single input and get the output.
But that’s not the only one.
You also have:
batch() when you want to process multiple inputs at once
stream() when you want to get output token by token like real-time responses


- Runnable Sequence
- Parallel Runnable
- Runnable Lambda
- Runnable Passthrough


# Tools
Tools are simply functions or external services that an LLM can use to do real-world tasks. On its own, an LLM
can only generate text, but with tools it can fetch live data, perform accurate calculations, access databases, or
execute actions. In short, tools extend an LLM from just thinking to actually doing things.

- Tool Binding
- Tool calling
- Tool Execution

# Agent
We use an LLM as the brain, tools to perform tasks, and our code
to define the logic together, this creates an agent.
LLM decides what to do,
tools help do the task,
and our code controls how everything works together.
Agent = Brain (LLM) + Tools + Control Logic (our code)