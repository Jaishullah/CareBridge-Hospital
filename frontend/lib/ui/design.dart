import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import '../core/public_data.dart';

abstract final class AppColors {
  static const navy = Color(0xff123d5b),
      teal = Color(0xff08675e),
      ink = Color(0xff18364b),
      muted = Color(0xff496474),
      line = Color(0xffd8e3e7),
      fog = Color(0xfff4f8fa),
      pale = Color(0xffe3f2ec);
  static Color fromHex(dynamic value, Color fallback) {
    final text = value?.toString().replaceFirst('#', '') ?? '';
    return RegExp(r'^[0-9a-fA-F]{6}$').hasMatch(text)
        ? Color(int.parse('FF$text', radix: 16))
        : fallback;
  }
}

abstract final class AppSpacing {
  static const double small = 8, medium = 16, large = 28;
}

abstract final class AppRadius {
  static const double card = 16, control = 10;
}

abstract final class AppTypography {
  static const title = TextStyle(
    fontSize: 32,
    height: 1.15,
    fontWeight: FontWeight.w700,
    letterSpacing: -1.3,
    color: AppColors.ink,
  );
  static const body = TextStyle(
    fontSize: 16,
    height: 1.5,
    color: AppColors.muted,
  );
}

ThemeData appTheme(RowData? settings) {
  final primary = AppColors.fromHex(settings?['primary_color'], AppColors.navy);
  final teal = AppColors.fromHex(settings?['secondary_color'], AppColors.teal);
  final scheme = ColorScheme.fromSeed(
    seedColor: primary,
  ).copyWith(primary: primary, secondary: teal);
  final border = OutlineInputBorder(
    borderSide: const BorderSide(color: AppColors.line),
    borderRadius: BorderRadius.circular(10),
  );
  return ThemeData(
    fontFamily: "CareBridgeSans",
    useMaterial3: true,
    colorScheme: scheme,
    scaffoldBackgroundColor: Colors.white,
    visualDensity: VisualDensity.standard,
    cardTheme: CardThemeData(
      color: Colors.white,
      surfaceTintColor: Colors.transparent,
      elevation: 0,
      shape: RoundedRectangleBorder(
        borderRadius: BorderRadius.circular(AppRadius.card),
        side: const BorderSide(color: AppColors.line),
      ),
    ),
    dividerTheme: const DividerThemeData(color: AppColors.line),
    filledButtonTheme: FilledButtonThemeData(
      style: FilledButton.styleFrom(
        padding: const EdgeInsets.symmetric(horizontal: 20, vertical: 14),
        shape: RoundedRectangleBorder(borderRadius: BorderRadius.circular(10)),
      ),
    ),
    inputDecorationTheme: InputDecorationTheme(
      filled: true,
      fillColor: Colors.white,
      border: border,
      enabledBorder: border,
      focusedBorder: border.copyWith(
        borderSide: BorderSide(color: teal, width: 2),
      ),
    ),
  );
}

class PageBody extends StatelessWidget {
  final Widget child;
  final double max;
  const PageBody({super.key, required this.child, this.max = 1180});
  @override
  Widget build(BuildContext context) => Center(
        child: ConstrainedBox(
          constraints: BoxConstraints(maxWidth: max),
          child: Padding(
            padding: EdgeInsets.symmetric(
              horizontal: MediaQuery.sizeOf(context).width < 600 ? 18 : 36,
              vertical: 28,
            ),
            child: child,
          ),
        ),
      );
}

class Panel extends StatelessWidget {
  final Widget child;
  final Color color;
  final double padding;
  const Panel({
    super.key,
    required this.child,
    this.color = Colors.white,
    this.padding = 20,
  });
  @override
  Widget build(BuildContext context) => Container(
        padding: EdgeInsets.all(padding),
        decoration: BoxDecoration(
          color: color,
          border: Border.all(color: AppColors.line),
          borderRadius: BorderRadius.circular(AppRadius.card),
        ),
        child: child,
      );
}

class SectionTitle extends StatelessWidget {
  final String title;
  final String? subtitle;
  const SectionTitle(this.title, {super.key, this.subtitle});
  @override
  Widget build(BuildContext context) => Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Semantics(header:true,child:Text(title, style: AppTypography.title)),
          if (subtitle != null) ...[
            const SizedBox(height: 6),
            Text(subtitle!, style: AppTypography.body),
          ],
        ],
      );
}

class DataView extends ConsumerWidget {
  final String path;
  final Widget Function(dynamic) builder;
  const DataView(this.path, this.builder, {super.key});
  @override
  Widget build(BuildContext context, WidgetRef ref) =>
      ref.watch(publicData(path)).when(
            data: builder,
            loading: () => const Padding(
              padding: EdgeInsets.all(24),
              child: Center(
                child: CircularProgressIndicator(semanticsLabel: 'Loading'),
              ),
            ),
            error: (e, _) => Panel(
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(e.toString(), style: AppTypography.body),
                  TextButton.icon(
                    onPressed: () => ref.invalidate(publicData(path)),
                    icon: const Icon(Icons.refresh),
                    label: const Text('Try again'),
                  ),
                ],
              ),
            ),
          );
}

class AdaptiveGrid extends StatelessWidget {
  final List<Widget> children;
  final double minimum;
  const AdaptiveGrid({super.key, required this.children, this.minimum = 250});
  @override
  Widget build(BuildContext context) => LayoutBuilder(
        builder: (context, box) {
          final count =
              ((box.maxWidth + 14) / (minimum + 14)).floor().clamp(1, 4);
          final width = (box.maxWidth - (count - 1) * 14) / count;
          return Wrap(
            spacing: 14,
            runSpacing: 14,
            children: [
              for (final child in children)
                SizedBox(width: width, child: child),
            ],
          );
        },
      );
}

class EmptyView extends StatelessWidget {
  final String message;
  const EmptyView(this.message, {super.key});
  @override
  Widget build(BuildContext context) => Panel(
        color: AppColors.fog,
        child: Text(message, style: AppTypography.body),
      );
}
