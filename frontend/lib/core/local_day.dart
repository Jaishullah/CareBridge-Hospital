Map<String, String> localDayBounds(DateTime day) => {
      'start_from':
          DateTime(day.year, day.month, day.day).toUtc().toIso8601String(),
      'start_before':
          DateTime(day.year, day.month, day.day + 1).toUtc().toIso8601String(),
    };
