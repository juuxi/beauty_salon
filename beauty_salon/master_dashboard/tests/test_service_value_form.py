from django.test import TestCase

from api.enumerations.models import Enumeration, Value
from api.models import (
    ClassifierNode,
    Parameter,
    ParameterNode,
    ParameterValueService,
    Service,
    StandardNode,
)
from master_dashboard.forms import ServiceValueForm


class ServiceValueFormTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.classifier = ClassifierNode.objects.create(
            name='Услуги',
            is_terminal=True,
        )
        cls.standard_node = StandardNode.objects.create(
            name='Парикмахерские услуги',
            base_class=cls.classifier,
        )
        cls.service = Service.objects.create(
            name='Стрижка',
            base_class=cls.standard_node,
            is_variant=True,
            cost=100,
        )
        cls.enumeration = Enumeration.objects.create(
            name='Цвет',
            data_type='str',
        )
        cls.white = Value.objects.create(
            enumeration=cls.enumeration,
            num=1,
            data='Белый',
        )
        cls.black = Value.objects.create(
            enumeration=cls.enumeration,
            num=2,
            data='Черный',
        )
        cls.parameter = Parameter.objects.create(
            name='Цвет волос',
            data_type='enum',
            enumeration=cls.enumeration,
        )
        ParameterNode.objects.create(
            standardnode=cls.standard_node,
            parameter=cls.parameter,
            num=1,
        )
        cls.parameter_value = ParameterValueService.objects.create(
            service=cls.service,
            parameter=cls.parameter,
            value=str(cls.white.pk),
        )

    def test_enum_update_uses_current_value_as_initial(self):
        form = ServiceValueForm(
            instance=self.parameter_value,
            param_id=self.parameter.pk,
            service_id=self.service.pk,
        )

        self.assertEqual(
            form.fields['enum_value'].initial,
            self.white.pk,
        )

    def test_enum_update_saves_value_data_instead_of_model_instance(self):
        form = ServiceValueForm(
            data={'enum_value': str(self.black.pk), 'form_value': ''},
            instance=self.parameter_value,
            param_id=self.parameter.pk,
            service_id=self.service.pk,
        )

        self.assertTrue(form.is_valid(), form.errors)
        saved = form.save()
        self.assertEqual(saved.value, 'Черный')
