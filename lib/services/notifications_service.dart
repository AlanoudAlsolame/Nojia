import 'package:cloud_firestore/cloud_firestore.dart';
import 'package:firebase_auth/firebase_auth.dart';
import 'package:nojia/model/alert.dart';

class NotificationsService {
  final FirebaseFirestore _firestore = FirebaseFirestore.instance;
  final FirebaseAuth _auth = FirebaseAuth.instance;

  /// 🔹 الطريقة القديمة: من مسار `users/{uid}/alerts`
  Stream<List<AlertItem>> streamUserAlerts() {
    final user = _auth.currentUser;
    if (user == null) return Stream.value([]);

    return _firestore
        .collection('users')
        .doc(user.uid)
        .collection('alerts')
        .orderBy('timestamp', descending: true)
        .limit(100)
        .snapshots()
        .map((snapshot) {
      return snapshot.docs.map((doc) => AlertItem.fromFirestore(doc)).toList();
    });
  }

  /// 🔹 الطريقة الجديدة: من المسار العام `/alerts`
  Stream<List<AlertItem>> streamGlobalAlerts() {
    return _firestore
        .collection('alerts')
        .orderBy('timestamp', descending: true)
        .limit(100)
        .snapshots()
        .map((snapshot) {
      return snapshot.docs.map((doc) => AlertItem.fromFirestore(doc)).toList();
    });
  }

  /// 🔸 حذف تنبيه من المسار القديم `users/{uid}/alerts`
  Future<void> removeUserAlert(String alertId) async {
    final user = FirebaseAuth.instance.currentUser;
    if (user != null) {
      await FirebaseFirestore.instance
          .collection('users')
          .doc(user.uid)
          .collection('alerts')
          .doc(alertId)
          .delete();
    }
  }

  /// 🔸 حذف تنبيه من المسار العام `/alerts`
  Future<void> removeGlobalAlert(String alertId) async {
    await FirebaseFirestore.instance.collection('alerts').doc(alertId).delete();
  }
}
