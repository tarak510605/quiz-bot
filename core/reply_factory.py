
from .constants import BOT_WELCOME_MESSAGE, PYTHON_QUESTION_LIST


def generate_bot_responses(message, session):
    bot_responses = []

    current_question_id = session.get("current_question_id")
    if not current_question_id:
        bot_responses.append(BOT_WELCOME_MESSAGE)

    success, error = record_current_answer(message, current_question_id, session)

    if not success:
        return [error]

    next_question, next_question_id = get_next_question(current_question_id)

    if next_question:
        bot_responses.append(next_question)
    else:
        final_response = generate_final_response(session)
        bot_responses.append(final_response)

    session["current_question_id"] = next_question_id
    session.save()

    return bot_responses


def record_current_answer(answer, current_question_id, session):
    '''
    Validates and stores the answer for the current question to django session.
    '''
    # If this is the first question (no current_question_id), just return success
    if current_question_id is None:
        return True, ""
    
    # Validate the question ID is within bounds
    if current_question_id < 0 or current_question_id >= len(PYTHON_QUESTION_LIST):
        return False, "Invalid question ID."
    
    # Get current question
    current_question = PYTHON_QUESTION_LIST[current_question_id]
    
    # Validate the answer is one of the options
    if answer not in current_question["options"]:
        return False, f"Please select one of the given options: {', '.join(current_question['options'])}"
    
    # Initialize answers dictionary if it doesn't exist
    if "answers" not in session:
        session["answers"] = {}
    
    # Store the answer
    session["answers"][current_question_id] = {
        "question": current_question["question_text"],
        "user_answer": answer,
        "correct_answer": current_question["answer"],
        "is_correct": answer == current_question["answer"]
    }
    
    session.save()
    return True, ""


def get_next_question(current_question_id):
    '''
    Fetches the next question from the PYTHON_QUESTION_LIST based on the current_question_id.
    '''
    # If no current question (first time), start with the first question
    if current_question_id is None:
        next_question_id = 0
    else:
        # Move to next question
        next_question_id = current_question_id + 1
    
    # Check if we've reached the end of the quiz
    if next_question_id >= len(PYTHON_QUESTION_LIST):
        return None, None
    
    # Get the next question
    question_data = PYTHON_QUESTION_LIST[next_question_id]
    
    # Format the question with options
    question_text = f"Question {next_question_id + 1}: {question_data['question_text']}\n\n"
    question_text += "Options:\n"
    for i, option in enumerate(question_data['options'], 1):
        question_text += f"{i}. {option}\n"
    question_text += "\nPlease type your answer exactly as shown above."
    
    return question_text, next_question_id


def generate_final_response(session):
    '''
    Creates a final result message including a score based on the answers
    by the user for questions in the PYTHON_QUESTION_LIST.
    '''
    answers = session.get("answers", {})
    total_questions = len(PYTHON_QUESTION_LIST)
    
    if not answers:
        return "Quiz completed, but no answers were recorded. Please try again."
    
    # Calculate score
    correct_answers = sum(1 for answer_data in answers.values() if answer_data["is_correct"])
    score_percentage = round((correct_answers / total_questions) * 100, 1)
    
    # Create response message
    response = f"🎉 Quiz Completed! 🎉\n\n"
    response += f"Your Results:\n"
    response += f"✅ Correct answers: {correct_answers} out of {total_questions}\n"
    response += f"📊 Score: {score_percentage}%\n\n"
    
    # Performance message based on score
    if score_percentage >= 90:
        response += "🏆 Excellent! You have a strong grasp of Python fundamentals!"
    elif score_percentage >= 80:
        response += "👍 Great job! You have a good understanding of Python."
    elif score_percentage >= 70:
        response += "👌 Good work! You have a solid foundation in Python."
    elif score_percentage >= 60:
        response += "📚 Not bad! Consider reviewing some Python concepts."
    else:
        response += "📖 Keep studying! There's room for improvement in your Python knowledge."
    
    response += f"\n\nDetailed Results:\n"
    response += "-" * 40 + "\n"
    
    # Show detailed results for each question
    for i in range(total_questions):
        if i in answers:
            answer_data = answers[i]
            status = "✅" if answer_data["is_correct"] else "❌"
            response += f"Q{i+1}: {status}\n"
            response += f"Your answer: {answer_data['user_answer']}\n"
            if not answer_data["is_correct"]:
                response += f"Correct answer: {answer_data['correct_answer']}\n"
            response += "\n"
        else:
            response += f"Q{i+1}: ❓ (Not answered)\n\n"
    
    response += "Thank you for taking the quiz! 🙏"
    
    return response
