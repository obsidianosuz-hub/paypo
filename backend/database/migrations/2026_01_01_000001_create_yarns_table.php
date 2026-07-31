<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration {
    public function up(): void {
        Schema::create('yarns', function (Blueprint $table) {
            $table->id();
            $table->string('name');
            $table->string('type');
            $table->string('color_code')->nullable();
            $table->string('color_name');
            $table->decimal('stock_kg', 10, 3)->default(0.000);
            $table->decimal('min_stock_kg', 10, 3)->default(10.000);
            $table->decimal('price_per_kg', 12, 2)->default(0.00);
            $table->timestamps();
        });

        Schema::create('yarn_transactions', function (Blueprint $table) {
            $table->id();
            $table->foreignId('yarn_id')->constrained()->cascadeOnDelete();
            $table->enum('type', ['in', 'out', 'production', 'defect']);
            $table->decimal('quantity_kg', 10, 3);
            $table->foreignId('user_id')->nullable();
            $table->text('note')->nullable();
            $table->timestamps();
        });
    }

    public function down(): void {
        Schema::dropIfExists('yarn_transactions');
        Schema::dropIfExists('yarns');
    }
};
