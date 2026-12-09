import json
import logging

from channels.generic.websocket import WebsocketConsumer

from core.models import GameSession

logger = logging.getLogger(__name__)


class GameConsumer(WebsocketConsumer):
    """
    Consumer class for game sessions.
    """

    def connect(self):
        self.session_id = self.scope["url_route"]["kwargs"]["session_id"]
        
        self.user = self.scope["user"]
        self.scope["visitor_id"] = self.user.visitor_id
        self.connected = False
        
        # TODO: validate the session and the user, add the player to GamePlayer
        self.game_session = GameSession.objects.filter(id=self.session_id).first()
        if not self.game_session:
            logger.warning("GameConsumer: session not found: %s", self.session_id)
            self.close_connection(message={"error": "Session not found."})
            return
        
        self.accept()
        self.connected = True
        self.safe_send({"info": self.game_session.category})
        self.safe_send({"info": self.user.username})

    def disconnect(self, close_code):
        self.connected = False
        self.close_connection(message={"info":"Disconnected."})
    
    def safe_send(self, event):
        if not getattr(self, "connected", False):
            return False
        
        try:
            self.send(text_data=json.dumps(event))
            return True
        
        except Exception:
            logger.warning("safe_send failed for session: %s", self.session_id)
            self.connected = False
            return False
    
    def close_connection(self, message={"info": "Connection is closing"}):
        self.safe_send({"message": message})
        self.connected = False
        self.close()

    