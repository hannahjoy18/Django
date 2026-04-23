from rest_framework import serializers
from .models import TodoList


class TodoListModelSerializer(serializers.ModelSerializer):
    class Meta:
        model  = TodoList
        fields = ["id", "title", "description", "status"]
        # user is excluded — it gets set automatically in the ViewSet
        # so the React frontend never needs to send a user ID