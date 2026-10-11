import os

from flask import Flask, jsonify, redirect, render_template, request, url_for
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import func


db = SQLAlchemy()


class Research(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(255), nullable=False)
    domain = db.Column(db.String(255), nullable=False)
    year = db.Column(db.Integer, nullable=False)
    author = db.Column(db.String(255), nullable=False)
    publication_type = db.Column(db.String(50), nullable=False)


def create_app(test_config=None):
    app = Flask(__name__, instance_relative_config=True)
    base_dir = os.path.abspath(os.path.dirname(__file__))
    app.config.from_mapping(
        SECRET_KEY='dev',
        SQLALCHEMY_DATABASE_URI=f'sqlite:///{os.path.join(base_dir, "research.db")}',
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
    )

    if test_config:
        app.config.update(test_config)

    db.init_app(app)
    CORS(app)

    with app.app_context():
        db.create_all()

    @app.route('/')
    def index():
        return render_template('index.html')

    @app.route('/api/research', methods=['GET', 'POST'])
    def get_research():
        try:
            author = request.args.get('author', '')
            year = request.args.get('year', '')
            domain = request.args.get('domain', '')
            publication_type = request.args.get('publication_type', '')

            query = Research.query

            if author:
                query = query.filter(Research.author.ilike(f"%{author}%"))
            if year:
                query = query.filter(Research.year == int(year))
            if domain:
                query = query.filter(Research.domain.ilike(f"%{domain}%"))
            if publication_type:
                query = query.filter(Research.publication_type == publication_type)

            results = query.all()
            serialized_results = [{
                'id': item.id,
                'author': item.author,
                'title': item.title,
                'year': item.year,
                'domain': item.domain,
                'publication_type': item.publication_type,
            } for item in results]
            return jsonify(serialized_results)
        except (TypeError, ValueError) as exc:
            return jsonify({'error': str(exc)}), 400
        except Exception as exc:
            return jsonify({'error': str(exc)}), 500

    @app.route('/add', methods=['POST'])
    def add():
        payload = request.get_json(silent=True) or {}
        title = payload.get('title', '')
        domain = payload.get('domain', '')
        year = payload.get('year')
        author = payload.get('author', '')
        publication_type = payload.get('publicationType', '')

        if not all([title, domain, author, publication_type]) or year in (None, ''):
            return jsonify({'error': 'Missing required fields'}), 400

        new_research = Research(
            title=title,
            domain=domain,
            year=int(year),
            author=author,
            publication_type=publication_type,
        )
        db.session.add(new_research)
        db.session.commit()
        return redirect('/')

    @app.route('/edit', methods=['POST'])
    def edit():
        payload = request.get_json(silent=True) or {}
        research_id = payload.get('id')
        if research_id is None:
            return jsonify({'error': 'Missing record id'}), 400

        research = Research.query.filter_by(id=research_id).first()
        if research is None:
            return jsonify({'error': 'Research item not found'}), 404

        research.title = payload.get('title', research.title)
        research.author = payload.get('author', research.author)
        research.domain = payload.get('domain', research.domain)
        research.publication_type = payload.get('publicationType', research.publication_type)

        year = payload.get('year')
        if year not in (None, ''):
            research.year = int(year)

        db.session.commit()
        return redirect(url_for('index'))

    @app.route('/delete', methods=['POST'])
    def delete():
        payload = request.get_json(silent=True) or {}
        research_id = payload.get('id')
        if research_id is None:
            return jsonify({'error': 'Missing record id'}), 400

        research = Research.query.filter_by(id=research_id).first()
        if research is None:
            return jsonify({'error': 'Research item not found'}), 404

        db.session.delete(research)
        db.session.commit()
        return redirect(url_for('index'))

    @app.route('/api/domain-distribution', methods=['GET'])
    def get_domian_distribution():
        domian_distribution = db.session.query(Research.domain, func.count()).group_by(Research.domain).all()
        result = [{'domain': domain, 'count': count} for domain, count in domian_distribution]
        return jsonify(result)

    @app.route('/api/yearly-publication-count', methods=['GET'])
    def get_yearly_publication_count():
        yearly_publication_count = db.session.query(Research.year, func.count()).group_by(Research.year).all()
        result = [{'year': year, 'count': count} for year, count in yearly_publication_count]
        return jsonify(result)

    @app.route('/api/publication-trend', methods=['GET'])
    def get_publication_trend():
        publication_trend = db.session.query(Research.year, func.count()).group_by(Research.year).order_by(Research.year).all()
        result = [{'year': year, 'count': count} for year, count in publication_trend]
        return jsonify(result)

    return app


app = create_app()


if __name__ == '__main__':
    app.run(debug=True)
