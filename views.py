from django.db.models import Count
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Task
from .serializers import TaskSerializer


class TaskViewSet(viewsets.ModelViewSet):
    queryset = Task.objects.all()
    serializer_class = TaskSerializer
    filter_backends = [filters.SearchFilter, filters.OrderingFilter]
    search_fields = ["title", "description"]
    ordering_fields = ["created_at", "updated_at", "due_date", "priority", "status"]

    def get_queryset(self):
        queryset = super().get_queryset()
        task_status = self.request.query_params.get("status")
        priority = self.request.query_params.get("priority")

        if task_status:
            queryset = queryset.filter(status=task_status)
        if priority:
            queryset = queryset.filter(priority=priority)
        return queryset

    @action(detail=True, methods=["post"])
    def complete(self, request, pk=None):
        task = self.get_object()
        task.status = Task.Status.DONE
        task.save(update_fields=["status", "updated_at"])
        serializer = self.get_serializer(task)
        return Response(serializer.data, status=status.HTTP_200_OK)

    @action(detail=False, methods=["get"])
    def stats(self, request):
        qs = self.get_queryset()
        by_status = {
            item["status"]: item["count"]
            for item in qs.values("status").annotate(count=Count("id"))
        }
        by_priority = {
            item["priority"]: item["count"]
            for item in qs.values("priority").annotate(count=Count("id"))
        }
        return Response(
            {
                "total": qs.count(),
                "by_status": by_status,
                "by_priority": by_priority,
            }
        )
