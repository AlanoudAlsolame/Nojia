import 'package:flutter/material.dart';
import 'package:flutter/services.dart';
import 'package:firebase_core/firebase_core.dart';
import 'package:provider/provider.dart';

// Providers
import 'package:nojia/providers/AuthProvider.dart';

// Screens
import 'Screens/StartScreen/start.dart';

Future<void> main() async {
  // تأكد من تهيئة الفلاتر
  WidgetsFlutterBinding.ensureInitialized();

  // تحديد اتجاه الشاشة - الوضع الطولي فقط
  await SystemChrome.setPreferredOrientations([
    DeviceOrientation.portraitUp,
  ]);

  // تهيئة Firebase
  await Firebase.initializeApp();
  print("✅ Firebase initialized");

  // تشغيل التطبيق مع MultiProvider
  runApp(
    MultiProvider(
      providers: [
        ChangeNotifierProvider(create: (_) => AuthProvider()),
        // يمكنك إضافة مزودين آخرين هنا لاحقًا
      ],
      child: const MyApp(),
    ),
  );
}

class MyApp extends StatelessWidget {
  const MyApp({super.key});

  @override
  Widget build(BuildContext context) {
    return MaterialApp(
      debugShowCheckedModeBanner: false,
      title: 'Nojia App',
      theme: ThemeData(
        primarySwatch: Colors.blue,
      ),
      home: const Start(),
    );
  }
}
