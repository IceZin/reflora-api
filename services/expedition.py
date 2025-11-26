from schemas.expedition import CreateExpedition

expeditions = {}
expedition_id = 0


class ExpeditionService:
    def create(self, user_id: int, data: CreateExpedition):
        expeditions[expedition_id] = {
            **data,
            "user_id": user_id,
            "participants": [user_id]
        }

    