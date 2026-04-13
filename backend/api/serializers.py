from rest_framework import serializers
from .models import UploadHistory


class EquipmentSerializer(serializers.Serializer):
    """Validates individual equipment records from CSV."""
    
    equipment_name = serializers.CharField(max_length=255)
    type = serializers.CharField(max_length=100)
    flowrate = serializers.FloatField()
    pressure = serializers.FloatField()
    temperature = serializers.FloatField()


class UploadHistorySerializer(serializers.ModelSerializer):
    """Serializes upload history for API responses."""
    
    class Meta:
        model = UploadHistory
        fields = [
            'id',
            'filename',
            'uploaded_at',
            'record_count',
            'avg_flowrate',
            'avg_pressure',
            'avg_temperature',
            'type_distribution',
            'raw_data',
        ]
        read_only_fields = fields


class UploadResponseSerializer(serializers.Serializer):
    """Response format for successful uploads."""
    
    id = serializers.IntegerField()
    filename = serializers.CharField()
    record_count = serializers.IntegerField()
    stats = serializers.DictField()
    type_distribution = serializers.DictField()
    data = serializers.ListField()
