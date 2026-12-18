import 'package:flutter/material.dart';

/// Clean Architecture Data Model for FinGuard Blockchain Anchor Record
class BlockchainRecordModel {
  final int id;
  final int documentId;
  final String transactionHash;
  final int? blockNumber;
  final String? contractAddress;
  final String documentHash;
  final String? blockchainTimestamp;
  final bool verificationStatus;
  final DateTime? createdAt;

  BlockchainRecordModel({
    required this.id,
    required this.documentId,
    required this.transactionHash,
    this.blockNumber,
    this.contractAddress,
    required this.documentHash,
    this.blockchainTimestamp,
    required this.verificationStatus,
    this.createdAt,
  });

  factory BlockchainRecordModel.fromJson(Map<String, dynamic> json) {
    return BlockchainRecordModel(
      id: json['id'] is int ? json['id'] : int.parse((json['id'] ?? 0).toString()),
      documentId: json['document_id'] is int ? json['document_id'] : int.parse((json['document_id'] ?? 0).toString()),
      transactionHash: json['transaction_hash'] ?? '',
      blockNumber: json['block_number'] != null ? int.tryParse(json['block_number'].toString()) : null,
      contractAddress: json['contract_address'],
      documentHash: json['document_hash'] ?? '',
      blockchainTimestamp: json['blockchain_timestamp'],
      verificationStatus: json['verification_status'] != false,
      createdAt: json['created_at'] != null ? DateTime.tryParse(json['created_at']) : null,
    );
  }

  Color get statusColor => verificationStatus ? const Color(0xFF10B981) : const Color(0xFFEF4444);
  String get statusText => verificationStatus ? '✓ Verified on Ethereum' : '⚠ Tamper Alert Detected';
}
