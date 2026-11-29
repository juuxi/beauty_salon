from types import SimpleNamespace
from unittest import TestCase
from unittest.mock import MagicMock, call, patch

from master_dashboard import views


class DashboardCardFunctionTests(TestCase):
    def test_order_card_is_marked_when_a_position_service_violates_constraints(self):
        orders = [SimpleNamespace(pk=2)]
        positions = [SimpleNamespace(service_id=7)]
        cursor = MagicMock()
        cursor.fetchone.side_effect = [(1250,), (False,),]

        with (
            patch.object(
                views.PaginatedListView,
                'get_context_data',
                return_value={'orders': orders},
            ),
            patch(
                'master_dashboard.views.OrderPosition.objects.filter',
                return_value=positions,
            ),
            patch(
                'master_dashboard.views.connection.cursor',
            ) as cursor_factory,
        ):
            cursor_factory.return_value.__enter__.return_value = cursor
            context = views.OrderView().get_context_data()

        self.assertFalse(context['orders'][0].constraints_met)
        self.assertEqual(
            cursor.execute.call_args_list,
            [
                call('SELECT calc_sum(%s)', [2]),
                call(
                    'SELECT service_constraints_met(%s)',
                    [7],
                ),
            ],
        )

    def test_order_position_cards_show_constraint_status(self):
        positions = [
            SimpleNamespace(service_id=4),
            SimpleNamespace(service_id=9),
        ]
        cursor = MagicMock()
        cursor.fetchone.side_effect = [(True,), (False,),]

        with (
            patch.object(
                views.PaginatedListView,
                'get_context_data',
                return_value={'positions': positions},
            ),
            patch(
                'master_dashboard.views.get_object_or_404',
                return_value=SimpleNamespace(pk=3),
            ),
            patch(
                'master_dashboard.views.connection.cursor',
            ) as cursor_factory,
        ):
            cursor_factory.return_value.__enter__.return_value = cursor
            context = views.OrderPositionListView(
                kwargs={'order_id': 3},
            ).get_context_data()

        self.assertEqual(
            [position.constraints_met for position in context['positions']],
            [True, False],
        )

    def test_service_cards_show_time_and_unit_from_tr_to(self):
        services = [SimpleNamespace(pk=4), SimpleNamespace(pk=9)]
        cursor = MagicMock()
        cursor.fetchone.side_effect = [
            (30, 'минут'),
            (True,),
            (2, 'часа'),
            (False,),
        ]

        with (
            patch.object(
                views.PaginatedListView,
                'get_context_data',
                return_value={'services': services},
            ),
            patch(
                'master_dashboard.views.connection.cursor',
            ) as cursor_factory,
        ):
            cursor_factory.return_value.__enter__.return_value = cursor
            context = views.ServiceListView().get_context_data()

        service_times = [
            (service.total_time, service.time_unit_name)
            for service in services
        ]
        self.assertEqual(service_times, [(30, 'минут'), (2, 'часа')])
        self.assertEqual(
            [service.constraints_met for service in services],
            [True, False],
        )
        self.assertEqual(context['services'], services)
        self.assertEqual(
            cursor.execute.call_args_list[0].args[1],
            [4],
        )
        self.assertEqual(
            cursor.execute.call_args_list[1].args,
            ('SELECT service_constraints_met(%s)', [4]),
        )
        self.assertEqual(
            cursor.execute.call_args_list[2].args[1],
            [9],
        )
        self.assertEqual(
            cursor.execute.call_args_list[3].args,
            ('SELECT service_constraints_met(%s)', [9]),
        )

    def test_order_cards_show_calc_sum_for_each_order(self):
        orders = [SimpleNamespace(pk=2), SimpleNamespace(pk=6)]
        cursor = MagicMock()
        cursor.fetchone.side_effect = [(1250,), (None,)]

        with (
            patch.object(
                views.PaginatedListView,
                'get_context_data',
                return_value={'orders': orders},
            ),
            patch(
                'master_dashboard.views.OrderPosition.objects.filter',
                return_value=[],
            ),
            patch(
                'master_dashboard.views.connection.cursor',
            ) as cursor_factory,
        ):
            cursor_factory.return_value.__enter__.return_value = cursor
            context = views.OrderView().get_context_data()

        self.assertEqual([order.calc_sum for order in orders], [1250, None])
        self.assertEqual(context['orders'], orders)
        self.assertEqual(
            cursor.execute.call_args_list[0].args,
            ('SELECT calc_sum(%s)', [2]),
        )
        self.assertEqual(
            cursor.execute.call_args_list[1].args,
            ('SELECT calc_sum(%s)', [6]),
        )
