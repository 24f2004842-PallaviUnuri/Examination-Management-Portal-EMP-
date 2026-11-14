
from celery import Celery

def make_celery(app):
    """
    Factory function that creates a Celery instance bound to the Flask app.

    Args:
        app: The Flask application instance.

    Returns:
        A configured Celery instance.
    """

    celery = Celery(app.import_name)

    celery.conf.update(app.config)
    
    celery = Celery(
    app.import_name,
    broker='redis://localhost:6379/0',
    backend='redis://localhost:6379/0'
)

    class ContextTask(celery.Task):
        """
        Custom Celery Task base class.
        Ensures every task runs inside a Flask application context.
        """
        def __call__(self, *args, **kwargs):
            with app.app_context():
                return self.run(*args, **kwargs)

    celery.Task = ContextTask

    return celery
