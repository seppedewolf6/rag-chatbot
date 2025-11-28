# app/rag.py
import numpy as np
from app.model import embed_text, generate_answer
from app.db import get_context

def cosine(a, b):
   # a en b zijn embedding vectors
   # Cosine similarity meet hoe gelijk twee vectors zijn in richting.
   # hoe dichterbij de embedding van de vraag bij de embedding van een regel ligt, hoe relevanter die regel is.
   a, b = np.array(a), np.array(b)
   return np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b))

def rag_query(question):
   contextdb = get_context()

   search_query_text = f"search_query: {question}"
   question_emb = embed_text(search_query_text)


   scored = []
   for item in contextdb:
       text_emb = item['embedding']
       sim = cosine(question_emb, text_emb)
       scored.append((sim, item))


   print(sorted(scored, reverse=True))
   top_items = sorted(scored, key=lambda x: x[0], reverse=True)[:3]


   context_text = "\n".join([item['content'] for _, item in top_items])
   sources = [
       {
           "id": item['id'],
           "type": item['type'],
           "game_name": item['game_name'],
           "content": item['content']
       }
       for _, item in top_items
   ]


   return {
       "context_text": context_text,
       "sources": sources
   }
