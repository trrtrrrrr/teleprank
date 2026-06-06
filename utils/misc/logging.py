import logging
from logging.handlers import RotatingFileHandler
from logging import StreamHandler

handler1 = RotatingFileHandler('/src/data/logs/errors.log', maxBytes=1000000, backupCount=10)
handler1.level = logging.ERROR
handler2 = StreamHandler()
handler2.level = logging.INFO
logging.basicConfig(format=u'%(filename)s [LINE:%(lineno)d] #%(levelname)-8s [%(asctime)s]  %(message)s',
                    level=logging.INFO,
                    handlers=[
                        handler1,
                        handler2
                    ])

logger = logging.getLogger('gino.engine._SAEngine')
logger.disabled = True
