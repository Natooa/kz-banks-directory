from rest_framework import serializers
from .models import Bank

class BankListSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Bank
        fields = ('id', 'name', 'bin', 'license_number', 'status', 'status_display', 'logo')

class BankDetailSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source='get_status_display', read_only=True)

    class Meta:
        model = Bank
        fields = '__all__'