from enum import Enum

class AlertState(Enum):
    NORMAL = "normal"
    ALERT = "alert"
    COOLDOWN = "cooldown"

class AlertStateMachine:
    def __init__(self, cooldown_epochs: int = 30):
        self.state = AlertState.NORMAL
        self.cooldown_epochs = cooldown_epochs
        self.cooldown_counter = 0
    
    def update(self, alert_triggered: bool) -> str:
        """
        Update state machine based on alert condition
        Returns current state as string
        """
        if self.state == AlertState.NORMAL:
            if alert_triggered:
                self.state = AlertState.ALERT
                return AlertState.ALERT.value
        
        elif self.state == AlertState.ALERT:
            if not alert_triggered:
                self.state = AlertState.COOLDOWN
                self.cooldown_counter = self.cooldown_epochs
                return AlertState.COOLDOWN.value
            else:
                return AlertState.ALERT.value
        
        elif self.state == AlertState.COOLDOWN:
            self.cooldown_counter -= 1
            if self.cooldown_counter <= 0:
                self.state = AlertState.NORMAL
                return AlertState.NORMAL.value
            else:
                return AlertState.COOLDOWN.value
        
        return self.state.value
    
    def get_status(self) -> dict:
        """Get current state machine status"""
        return {
            "state": self.state.value,
            "cooldown_remaining": self.cooldown_counter if self.state == AlertState.COOLDOWN else 0
        }
