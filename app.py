from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import uuid

app = Flask(__name__)

# Конфигурация базы данных
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///advertisements.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


# Модель объявления
class Advertisement(db.Model):
    __tablename__ = 'advertisements'

    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    owner = db.Column(db.String(100), nullable=False)

    def to_dict(self):
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'owner': self.owner
        }


# Создание таблиц
with app.app_context():
    db.create_all()


# Вспомогательная функция для валидации
def validate_advertisement_data(data, partial=False):
    errors = []

    if not partial or 'title' in data:
        if not data.get('title') or len(data['title'].strip()) == 0:
            errors.append('Title is required')
        elif len(data['title']) > 100:
            errors.append('Title must be less than 100 characters')

    if not partial or 'description' in data:
        if not data.get('description') or len(data['description'].strip()) == 0:
            errors.append('Description is required')

    if not partial or 'owner' in data:
        if not data.get('owner') or len(data['owner'].strip()) == 0:
            errors.append('Owner is required')
        elif len(data['owner']) > 100:
            errors.append('Owner name must be less than 100 characters')

    return errors


# 1. Создание объявления (POST)
@app.route('/api/advertisements', methods=['POST'])
def create_advertisement():
    try:
        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Валидация данных
        errors = validate_advertisement_data(data)
        if errors:
            return jsonify({'errors': errors}), 400

        # Создание нового объявления
        advertisement = Advertisement(
            title=data['title'].strip(),
            description=data['description'].strip(),
            owner=data['owner'].strip()
        )

        db.session.add(advertisement)
        db.session.commit()

        return jsonify({
            'message': 'Advertisement created successfully',
            'advertisement': advertisement.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# 2. Получение всех объявлений (GET)
@app.route('/api/advertisements', methods=['GET'])
def get_advertisements():
    try:
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)

        # Пагинация
        pagination = Advertisement.query.order_by(Advertisement.created_at.desc()).paginate(
            page=page, per_page=per_page, error_out=False
        )

        advertisements = [adv.to_dict() for adv in pagination.items]

        return jsonify({
            'advertisements': advertisements,
            'total': pagination.total,
            'page': pagination.page,
            'pages': pagination.pages,
            'per_page': pagination.per_page
        }), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# 3. Получение одного объявления (GET)
@app.route('/api/advertisements/<string:advertisement_id>', methods=['GET'])
def get_advertisement(advertisement_id):
    try:
        advertisement = Advertisement.query.get(advertisement_id)

        if not advertisement:
            return jsonify({'error': 'Advertisement not found'}), 404

        return jsonify({'advertisement': advertisement.to_dict()}), 200

    except Exception as e:
        return jsonify({'error': str(e)}), 500


# 4. Обновление объявления (PUT)
@app.route('/api/advertisements/<string:advertisement_id>', methods=['PUT'])
def update_advertisement(advertisement_id):
    try:
        advertisement = Advertisement.query.get(advertisement_id)

        if not advertisement:
            return jsonify({'error': 'Advertisement not found'}), 404

        data = request.get_json()

        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Валидация данных (частичная)
        errors = validate_advertisement_data(data, partial=True)
        if errors:
            return jsonify({'errors': errors}), 400

        # Обновление полей
        if 'title' in data:
            advertisement.title = data['title'].strip()
        if 'description' in data:
            advertisement.description = data['description'].strip()
        if 'owner' in data:
            advertisement.owner = data['owner'].strip()

        db.session.commit()

        return jsonify({
            'message': 'Advertisement updated successfully',
            'advertisement': advertisement.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# 5. Удаление объявления (DELETE)
@app.route('/api/advertisements/<string:advertisement_id>', methods=['DELETE'])
def delete_advertisement(advertisement_id):
    try:
        advertisement = Advertisement.query.get(advertisement_id)

        if not advertisement:
            return jsonify({'error': 'Advertisement not found'}), 404

        db.session.delete(advertisement)
        db.session.commit()

        return jsonify({
            'message': 'Advertisement deleted successfully'
        }), 200

    except Exception as e:
        db.session.rollback()
        return jsonify({'error': str(e)}), 500


# Обработка ошибок
@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Not found'}), 404


@app.errorhandler(405)
def method_not_allowed(error):
    return jsonify({'error': 'Method not allowed'}), 405


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)