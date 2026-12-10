from rest_framework.views import APIView
from care.services import audit


class ClinicalAPIView(APIView):
    def handle_exception(self, exc):
        response = super().handle_exception(exc)
        user = self.request.user
        if response.status_code in (403, 404) and user.is_authenticated:
            # Record the caller and campus only. Guessed identifiers, search terms
            # and submitted clinical fields do not belong in the operations log.
            audit(user, "ehr.access.denied", user, user.location_id)
        return response
