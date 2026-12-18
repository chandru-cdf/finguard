// FinGuard Widget Smoke Test
import 'package:flutter_test/flutter_test.dart';
import 'package:shared_preferences/shared_preferences.dart';
import 'package:finguard_frontend/services/storage_service.dart';
import 'package:finguard_frontend/main.dart';
import 'package:finguard_frontend/screens/splash/splash_screen.dart';

void main() {
  testWidgets('FinGuard root app & Splash Screen Smoke Test', (WidgetTester tester) async {
    SharedPreferences.setMockInitialValues({});
    await StorageService.init();

    // Build FinGuard root app
    await tester.pumpWidget(const FinGuardApp());

    // Verify splash screen initializes
    expect(find.byType(SplashScreen), findsOneWidget);

    // Advance fake async timer past splash duration (3 seconds)
    await tester.pump(const Duration(seconds: 3));
  });
}
