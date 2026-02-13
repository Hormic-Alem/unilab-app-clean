import json
import os

from app import app, db, User, Question, Stat, Ticket

DATA_DIR = 'data'


def read_json_file(path, default):
    if not os.path.exists(path):
        return default
    with open(path, 'r', encoding='utf-8') as f:
        return json.load(f)


def migrate_users():
    users = read_json_file(os.path.join(DATA_DIR, 'users.json'), [])
    for u in users:
        existing = User.query.get(u['username'])
        if existing:
            continue

        row = User(
            username=u['username'],
            email=u['email'],
            password=u['password'],
            active=u.get('active', False),
            role=u.get('role', 'user'),
            progress=u.get('progress', {'completed_questions': [], 'by_category': {}}),
            avatar_url=u.get('avatar_url')
        )
        db.session.add(row)


def migrate_questions():
    questions = read_json_file(os.path.join(DATA_DIR, 'questions.json'), [])
    for q in questions:
        existing = Question.query.get(q['id'])
        if existing:
            continue

        options = q.get('options', ['', '', ''])
        options += [''] * (3 - len(options))

        row = Question(
            id=q['id'],
            category=q.get('category', ''),
            question=q.get('question', ''),
            option1=options[0],
            option2=options[1],
            option3=options[2],
            answer=q.get('answer', ''),
        )
        db.session.add(row)


def migrate_stats():
    stats = read_json_file(os.path.join(DATA_DIR, 'stats.json'), {})
    for question_id, values in stats.items():
        existing = Stat.query.get(question_id)
        if existing:
            continue

        row = Stat(
            question_id=question_id,
            correct=int(values.get('correct', 0)),
            wrong=int(values.get('wrong', 0))
        )
        db.session.add(row)


def migrate_tickets():
    tickets = read_json_file(os.path.join(DATA_DIR, 'tickets.json'), [])
    for t in tickets:
        existing = Ticket.query.get(t['id'])
        if existing:
            continue

        row = Ticket(
            id=t['id'],
            email=t.get('email', '').lower(),
            plan=t.get('plan', 'pro'),
            amount=int(t.get('amount', 0)),
            payment_method=t.get('payment_method', 'mercado_pago_manual'),
            status=t.get('status', 'pending'),
            created_at=t.get('created_at', ''),
            paid_at=t.get('paid_at')
        )
        db.session.add(row)


def main():
    with app.app_context():
        db.create_all()
        migrate_users()
        migrate_questions()
        migrate_stats()
        migrate_tickets()
        db.session.commit()
    print('Migración completada sin duplicados.')


if __name__ == '__main__':
    main()
