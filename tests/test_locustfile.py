from locustfile import BookingReader, BookingWriter
from config.settings import settings


def test_reader_tasks_are_registered_with_expected_weights():
    names = [task.__name__ for task in BookingReader.tasks]
    assert names.count("list_bookings") == 4
    assert names.count("view_booking") == 3
    assert names.count("ping") == 1


def test_writer_availability_follows_setting():
    assert BookingWriter.abstract is not settings.write_enabled
