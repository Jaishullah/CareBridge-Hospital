import 'dart:async';
import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:go_router/go_router.dart';
import '../core/api.dart';
import '../core/local_day.dart';
import '../core/request_key.dart';
import '../core/public_data.dart';
import '../ui/design.dart';
import 'account/routes.dart';

export '../core/local_day.dart' show localDayBounds;

part 'public/directory.dart';
part 'public/booking.dart';
part 'public/content.dart';

class HomePage extends StatefulWidget {
  const HomePage({super.key});
  @override
  State<HomePage> createState() => _HomeState();
}
class _HomeState extends State<HomePage> {
  final query = TextEditingController();
  @override
  void dispose() {
    query.dispose();
    super.dispose();
  }
  void search() => context.go(Uri(path: '/doctors',queryParameters: {'search':query.text.trim()}).toString());
  @override
  Widget build(BuildContext context) {
    final w = MediaQuery.sizeOf(context).width;
    final intro = Padding(
      padding: EdgeInsets.all(w < 700 ? 24 : 40),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Text(
            'Find the right care team.',
            style: TextStyle(
              fontSize: w < 650 ? 38 : 54,
              height: 1.04,
              fontWeight: FontWeight.w700,
              color: Colors.white,
              letterSpacing: -2.5,
            ),
          ),
          const SizedBox(height: 12),
          const Text(
            'Choose a specialist, compare appointment times and plan your visit across our campuses.',
            style: TextStyle(color: Color(0xffe1eef0),fontSize:16,height:1.5),
          ),
          const SizedBox(height: 18),
          TextField(
            textInputAction: TextInputAction.search,
            controller: query,
            onSubmitted: (_) => search(),
            decoration: InputDecoration(
              hintText: 'Search doctors or specialties',
              suffixIcon: IconButton(tooltip:'Search physicians',onPressed:search,icon:const Icon(Icons.search)),
            ),
          ),
          const SizedBox(height: 12),
          FilledButton.icon(
            style:FilledButton.styleFrom(backgroundColor:Colors.white,foregroundColor:AppColors.navy),
            onPressed: () => context.go('/doctors'),
            icon: const Icon(Icons.calendar_month),
            label: const Text('Book an appointment'),
          ),
        ],
      ),
    );
    final photo = Image.asset(
      'assets/care.jpg',
      fit: BoxFit.cover,
      semanticLabel: 'A clinician in a hospital setting',
      width: double.infinity,
      height: w < 720 ? 195 : 360,
    );
    return PageBody(
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.stretch,
        children: [
          ClipRRect(
            borderRadius: BorderRadius.circular(18),
            child: ColoredBox(
              color: AppColors.navy,
              child: w < 720
                  ? Column(children: [intro, photo])
                  : Row(
                      children: [
                        Expanded(child: intro),
                        Expanded(child: photo),
                      ],
                    ),
            ),
          ),
          const SizedBox(height: 24),
          AdaptiveGrid(
            minimum: 220,
            children: [
              for (final link in [
                (
                  Icons.person_search,
                  'Find a doctor',
                  'Search the physician directory.',
                  '/doctors',
                ),
                (
                  Icons.apartment,
                  'Explore departments',
                  'Browse services by specialty.',
                  '/departments',
                ),
                (
                  Icons.map_outlined,
                  'Plan your visit',
                  'Find a hospital location.',
                  '/locations',
                ),
              ])
                _LinkCard(link.$1, link.$2, link.$3, () => context.go(link.$4)),
            ],
          ),
          const SizedBox(height: 30),
          Row(
            children: [
              const Expanded(child: SectionTitle('Medical specialties')),
              TextButton(
                onPressed: () => context.go('/departments'),
                child: const Text('View all'),
              ),
            ],
          ),
          const SizedBox(height: 14),
          DataView(
            'departments/?page_size=4',
            (v) => AdaptiveGrid(
              children: [
                for (final d in rows(v).take(4))
                  _LinkCard(
                    Icons.hub_outlined,
                    d['name'].toString(),
                    d['location_name']?.toString() ?? '',
                    () => context.go('/departments/${d['id']}'),
                  ),
              ],
            ),
          ),
          const SizedBox(height: 30),
          const SectionTitle('Meet our physicians'),
          const SizedBox(height: 14),
          DataView(
            'doctors/?page_size=3',
            (v) => AdaptiveGrid(
              children: [for (final d in rows(v).take(3)) DoctorCard(d)],
            ),
          ),
          const SizedBox(height: 30),
          const SectionTitle('Patient information'),
          const SizedBox(height: 14),
          AdaptiveGrid(
            children: [
              _LinkCard(
                Icons.menu_book_outlined,
                'Patient and visitor guide',
                'Practical information for your visit. ',
                () => context.go('/pages'),
              ),
              _LinkCard(
                Icons.library_books_outlined,
                'Health library',
                'Read the hospital’s published articles.',
                () => context.go('/articles'),
              ),
              _LinkCard(
                Icons.support_agent,
                'Contact the team',
                'Ask a non-urgent administrative question.',
                () => context.go('/contact'),
              ),
            ],
          ),
          const SizedBox(height: 20),
          const Panel(
            color: AppColors.fog,
            child: Text(
              'Emergency care: For an immediate emergency, contact your local emergency service. This demonstration portal does not monitor urgent requests.',
            ),
          ),
        ],
      ),
    );
  }
}

class _LinkCard extends StatelessWidget {
  final IconData icon;
  final String title, body;
  final VoidCallback open;
  const _LinkCard(this.icon, this.title, this.body, this.open);
  @override
  Widget build(BuildContext context) => Semantics(
    button: true,
    child: Material(
      color: Colors.transparent,
      child: InkWell(
        borderRadius: BorderRadius.circular(16),
        onTap: open,
        child: Panel(
          child: Column(
            crossAxisAlignment: CrossAxisAlignment.start,
            children: [
              Icon(icon, color: AppColors.teal),
              const SizedBox(height: 10),
              Text(
                title,
                style: const TextStyle(
                  fontSize: 19,
                  fontWeight: FontWeight.w700,
                ),
              ),
              const SizedBox(height: 4),
              Text(body, style: AppTypography.body),
            ],
          ),
        ),
      ),
    ),
  );
}
