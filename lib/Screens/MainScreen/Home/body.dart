import 'package:flutter/material.dart';
import 'package:nojia/Screens/MainScreen/Home/alert.dart';
import 'package:nojia/Screens/MainScreen/Home/displyCam.dart';
import 'package:nojia/constants.dart';
import 'package:nojia/services/notifications_service.dart';

class HomeScreen extends StatefulWidget {
  const HomeScreen({super.key});

  @override
  State<HomeScreen> createState() => _HomeScreenState();
}

class _HomeScreenState extends State<HomeScreen>
    with AutomaticKeepAliveClientMixin {
  bool isExpanded = false;
  final NotificationsService _notificationsService = NotificationsService();

  @override
  bool get wantKeepAlive => true; // Keep the state alive when navigating

  @override
  Widget build(BuildContext context) {
    super.build(context);
    return Container(
      decoration: const BoxDecoration(
        gradient: LinearGradient(
          colors: [Colors.white, AppColors.BackgroundColor],
          begin: Alignment.topCenter,
          end: Alignment.bottomCenter,
        ),
      ),
      child: ListView(
        children: [
          _buildHeader(),
          const CameraFeedWidget(
            isActive: true,
          ),
          AlertsSectionWidget(
            notificationsService: _notificationsService,
            isExpanded: isExpanded,
            onExpandToggle: () => setState(() => isExpanded = !isExpanded),
          ),
        ],
      ),
    );
  }

  Widget _buildHeader() {
    return Container(
      padding: const EdgeInsets.all(16),
      child: Row(
        mainAxisAlignment: MainAxisAlignment.center,
        children: [
          Image.asset(AppImages.logo, height: 40),
          const SizedBox(width: 8),
          const Text(
            'نجية',
            style: TextStyle(
              fontSize: 20,
              color: AppColors.primaryColor,
              fontWeight: FontWeight.bold,
            ),
          ),
        ],
      ),
    );
  }
}
