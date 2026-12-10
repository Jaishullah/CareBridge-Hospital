# Flutter verification

Flutter 3.38.5 and Dart 3.10.4 were used on Linux. Static analysis reported no issues. Four widget tests opened the homepage, tapped the booking button and verified the physician directory at viewport widths of 375, 768, 1024 and 1440 pixels. All four passed, including checks for layout exceptions.

The archive includes the compiled release and the source. Windows Docker Desktop startup and production load capacity have not been measured in this environment.

The pharmacy release passed six Flutter widget tests in total. Two additional tests opened the pharmacist inventory and stock receipt dialog at widths of 375 and 1200 pixels. Static analysis and the updated compiled web release succeeded.
