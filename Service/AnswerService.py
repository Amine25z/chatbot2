
import numpy as np

from Model.PrompToVector import text_to_vector
from Model.Question import Question
from Model.MetaEmbed import MetaEmbed
from Model.KnowledgeBase import KnowledgeBase
from Service.AnswerGenerator import AnswerGenerator


class AnswerService:

    MANUAL_THRESHOLD = 0.75
    KNOWLEDGE_THRESHOLD = 0.45

    @classmethod
    def get_answer(cls, question):
        if not question or not question.strip():
            return None

        clarification = AnswerGenerator.clarify(question)
        if clarification:
            return clarification

        # Convert the user's question into an embedding
        question_embedding = np.array(
            text_to_vector(question),
            dtype=float
        )

        # Load all stored embeddings
        embeddings = MetaEmbed.load()

        best_manual_answer = None
        best_manual_similarity = -1.0

        for item in embeddings:
            if not item.question_embedding:
                continue

            stored_embedding = np.array(
                item.question_embedding,
                dtype=float
            )

            # Skip embeddings with incompatible dimensions
            if stored_embedding.shape != question_embedding.shape:
                continue

            # Calculate cosine similarity
            denominator = (
                np.linalg.norm(question_embedding)
                * np.linalg.norm(stored_embedding)
            )

            if denominator == 0:
                continue

            similarity = np.dot(
                question_embedding,
                stored_embedding
            ) / denominator

            # Keep the most similar answer
            if similarity > best_manual_similarity:
                best_manual_similarity = similarity
                best_manual_answer = item.answer

        knowledge_results = KnowledgeBase.search(
            question,
            threshold=cls.KNOWLEDGE_THRESHOLD
        )

        best_knowledge_answer = None
        best_knowledge_similarity = -1.0
        if knowledge_results:
            best_knowledge_answer = AnswerGenerator.generate(knowledge_results)
            best_knowledge_similarity = knowledge_results[0]["score"]

        # Both sources are scored independently so an indexed knowledge base
        # cannot hide a valid manually registered answer.
        if (
            best_manual_similarity >= cls.MANUAL_THRESHOLD
            and best_manual_similarity >= best_knowledge_similarity
        ):
            return best_manual_answer

        if best_knowledge_similarity >= cls.KNOWLEDGE_THRESHOLD:
            return best_knowledge_answer

        if best_manual_similarity >= cls.MANUAL_THRESHOLD:
            return best_manual_answer

        return None

    @classmethod
    def register_question_answer(cls, question_text, answer_text):
        # 1. Save the question
        question = Question(
            id=None,
            question=question_text
        )

        if not Question.save(question):
            return False

        # 2. Generate the question embedding
        embedding = text_to_vector(question_text)

        # 3. Save the embedding and answer
        meta = MetaEmbed(
            question_embedding=embedding,
            answer=answer_text,
            question_embedding_id=None
        )

        if not MetaEmbed.save(meta):
            # Roll back the question if embedding saving fails
            Question.delete(question.id)
            return False

        return True
