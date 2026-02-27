from transformers import pipeline
import torch

def model(document, question, temperature=0.0):
    """
    Extract information from a document using a question-answering model.
    
    Args:
        document (str): The input text to analyze
        question (str): The question to answer based on the document
        
    Returns:
        str: The extracted answer
    """
    # Initialize device
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    
    # Create question-answering pipeline
    qa_pipeline = pipeline(
        task="question-answering",
        model="deepset/roberta-base-squad2",
        device=device
    )
    
    # Get the answer
    result = qa_pipeline(
        question=question,
        context=document,
        temperature=temperature,
    )
    
    # Return just the answer text
    return result['answer']

# Test the model
if __name__ == "__main__":
    document = "Albert Einstein was a German-born theoretical physicist who developed the theory of relativity, one of the two pillars of modern physics. His work is also known for its influence on the philosophy of science."
    question = "Who was Albert Einstein?"
    answer = model(document, question, 0.7)
    
    print(answer)
    