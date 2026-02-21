from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from langchain_core.messages import HumanMessage, AIMessage

# from configuration import app_graph, system_prompt
from src.web_request.model.chat_request import ChatRequest


class WebRequestUseCase:
    def __init__(self, configuration):
        self.configuration = configuration

    async def chat(self, request: ChatRequest):
        if not request.messages:
            raise HTTPException(status_code=400, detail="Aucun message fourni")

        # Dernière question utilisateur
        last_user_msg = next((m for m in reversed(request.messages) if m.role == "user"),
                             None)
        if not last_user_msg:
            raise HTTPException(status_code=400,
                                detail="Aucun message utilisateur trouvé")

        question = last_user_msg.content

        # Historique au format LangChain messages
        history = []
        for msg in request.messages[:-1]:
            if msg.role == "user":
                history.append(HumanMessage(content=msg.content))
            elif msg.role == "assistant":
                history.append(AIMessage(content=msg.content))

        # Ajoute le prompt système + historique + question actuelle
        full_messages = [
            AIMessage(content=self.configuration.system_prompt),
            *history,
            HumanMessage(content=question)
        ]

        if request.stream:
            # Streaming (adapté pour agent)
            async def stream_generator():
                try:
                    full = ""
                    async for chunk in self.configuration.app_graph.astream_events(
                            {"messages": full_messages},
                            version="v2"
                    ):
                        if chunk["event"] == "on_chat_model_stream":
                            token = chunk["data"]["chunk"].content
                            if token:
                                full += token
                                yield f"data: {token}\n\n"
                    yield "data: [DONE]\n\n"
                except Exception as e:
                    yield f"data: [ERROR] {str(e)}\n\n"
                    yield "data: [DONE]\n\n"

            return StreamingResponse(
                stream_generator(),
                media_type="text/event-stream",
                headers={"Cache-Control": "no-cache"}
            )

        else:
            try:
                result = await self.configuration.app_graph.ainvoke({"messages": full_messages})
                final_msg = result["messages"][-1]
                response_text = final_msg.content if not final_msg.tool_calls else "[Agent a appelé des tools – voir logs]"
                return {"response": response_text}
            except Exception as e:
                import traceback
                traceback.print_exc()  # Pour debug
                raise HTTPException(status_code=500, detail=str(e))
