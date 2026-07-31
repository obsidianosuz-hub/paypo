<?php

use Illuminate\Database\Migrations\Migration;
use Illuminate\Database\Schema\Blueprint;
use Illuminate\Support\Facades\Schema;

return new class extends Migration {
    public function up(): void {
        Schema::create('sock_categories', function (Blueprint $table) {
            $table->id();
            $table->string('name');
            $table->string('slug')->unique();
            $table->timestamps();
        });

        Schema::create('sock_products', function (Blueprint $table) {
            $table->id();
            $table->foreignId('category_id')->constrained('sock_categories');
            $table->string('name');
            $table->string('article_code')->unique();
            $table->string('size');
            $table->integer('pairs_per_pack')->default(12);
            $table->integer('stock_packs')->default(0);
            $table->integer('stock_pairs')->default(0);
            $table->integer('min_stock_packs')->default(50);
            $table->decimal('price_per_pack', 12, 2);
            $table->decimal('price_per_pair', 12, 2);
            $table->timestamps();
        });
    }

    public function down(): void {
        Schema::dropIfExists('sock_products');
        Schema::dropIfExists('sock_categories');
    }
};
