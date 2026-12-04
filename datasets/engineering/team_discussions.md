# Team Discussion Log – Q3 2024

## 2024-07-10 – Vector Database Options

**Alice:** We need to decide on a vector store. I looked at Chroma, Weaviate, Pinecone, and Qdrant.  
**Bob:** Pinecone has the best managed experience but it's expensive at scale. For the hackathon, Chroma or Qdrant seem better.  
**Carol:** Chroma has an in-process Python mode that would eliminate a service dependency entirely.  
**Alice:** Agreed. We'll use NumPy + SQLite as the vector store for the demo, and revisit after the hackathon.  
**Decision:** NumPy cosine similarity over SQLite BLOB storage for the demo. Revisit with Qdrant post-hackathon.

---

## 2024-08-05 – Chunking Strategy

**Bob:** Our current fixed-size chunking at 1000 chars is losing context. Some ADRs are being split mid-sentence.  
**Carol:** Semantic chunking with sentence-transformers would help but adds latency.  
**Alice:** Let's use a 400-char window with 80-char overlap. It's simple, fast, and good enough for the hackathon.  
**Decision:** 400 chars with 80-char overlap. We'll evaluate sentence chunking post-hackathon.

---

## 2024-09-20 – RRF vs Cross-Encoder Reranking

**Carol:** RRF is fast and interpretable but cross-encoders perform better on BEIR benchmarks.  
**Bob:** Cross-encoders require an inference call per pair, making them 10–50x slower for large corpora.  
**Alice:** Let's ship RRF now. If evaluation shows a gap, we add a cross-encoder as an optional reranking step.  
**Decision:** RRF as default fusion strategy. Cross-encoder reranking optional and configurable per brain.

---

## 2024-10-15 – Contradiction Detection

**Bob:** We now have multiple ADRs that contradict each other (ADR-002 says Postgres, ADR-005 says SQLite).  
**Alice:** That's intended. ADR-002 is superseded by ADR-005. The system should recognise that.  
**Carol:** We need a knowledge status field: proposal, approved, deployed, superseded, retracted.  
**Decision:** Add `status` field to KnowledgeRevision. Use it to filter results during retrieval.

---

## 2024-11-01 – Hackathon Team Naming

**Alice:** Let's name our hackathon entry "SecondMind".  
**Bob:** Fits the idea of an external knowledge brain.  
**Carol:** Approved. It reflects the idea of augmenting team cognition.  
**Decision:** Project name is SecondMind.
